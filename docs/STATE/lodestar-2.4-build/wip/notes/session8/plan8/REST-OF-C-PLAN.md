# THE REST OF STAGE C (LODESTAR 2.5.0) — re-planned against the tree C-core left (ruling 16 aside)

Planner `Crest-plan`, session 8 (A174), 2026-12-05, from 05:04Z (date -u); the plan written by 05:16Z. Model: NOT the lead's — every claim
below carries its command or probe; the lead re-runs before use. B = `/tmp/claude-0/s/422178489013/scratchpad/build`.
Tree judged: `89e70076` (the main tree's HEAD when checked (QC-3 row 1), 0 status lines), as a scratch copy `$B/scratch/Crest-plan/tree`
(`git archive 89e70076 src tests tools pyproject.toml lodestar`; import proven: `…/scratch/Crest-plan/tree/src/schedule_forensics/__init__.py`).
**REVISED in place by `Crest-revise` (2026-12-05, from 05:28Z) after the two attacks `Crest-law1` (SK8L-01…05) and `Crest-arch`
(SK8A-01…08): every change carries its finding's id; the rulings, with the reviser's own executed lines, are in `$B/plan8/REVISION8.md`;
the reviser's probes are `$B/scratch/Crest-revise/{p_nav,p_empty,p_owners}.py` and its mutant `$B/scratch/Crest-revise/mutW`.**
Probes: `$B/scratch/Crest-plan/probes/p1…p6*.py`, each with its `.out`. Baseline on the copy:
`tests/lodestar/test_lodestar_studio_schedule_controls.py tests/lodestar/test_lodestar_schedule_actions.py` → "68 passed in 34.30s".
Sources read: COMMON-S8; the brief; CONTRACT (the ask, rulings 1-18, G35, G39, G49, G50, G51, R-L1, D5, D7); STAGE-RULES; session 7's
STAGE-C-PLAN (whole), the old briefs C-COMMON C0 C1a C1b C1c C2b C5b C6 C10, B11fix (brief, notes, patch), B11-verify V1-V4;
Ccore.md; S8-lead.md; NEXT-SESSION's stage-B/C bullets; map C-M4 §1. NOT read whole (budget): REVISION-C (its rows are cited
inside the old plan and briefs), C-M1 / C-M2 (their facts re-run here where a brief rests on them), C-M3 (ruling 16: OUT).

## (a) What the tree holds now — every item of the old IN briefs

BUILT = in `89e70076` with the named function / test. PARTLY = what is missing. NOT = not built (with the executed evidence).
SUPERSEDED = a C-core decision replaced it (kept unless refuted). Probe lines are quoted from `probes/*.out`.

### C0 (the instruments)
| item | status |
|---|---|
| 1 fixture schedules with every sentinel | PARTLY — `test_lodestar_studio_schedule_controls.py::plan()` (Title/task 0, unflagged, left-out by lane, picker alias, five marks, Flag3 set on no task). Missing: the eight other properties of G35, Notes, inactive / undated / reversed / nameless tasks, an elapsed task, two day lengths (probe p1 makes one by `ToTime 17→19`: per_day 480/600), a file with no Text and no Flag field |
| 2 states registry `STATES` through real routes | NOT (the C-core file builds states inline) → Z |
| 3 the form reader | PARTLY — `_Reader`/`Form`/`Page` in the C-core file: refuses a checkbox, form-in-form, `form=`, a named button on a schedule form, repeated ids. Missing: held to a REAL no-script browser; "no press" for a disabled button; "posts nothing" for `required`-empty / pattern-refused → Z |
| 4 rules over every state; rule (v) (no dead visible control with scripting off) | NOT → P1 lands rule (v)'s fix and its own test; Z lands the census over every state |
| 5 sweep of schedule states in four views asserting `dataset.theme`; `focus_ring` | NOT (Ccore UNVERIFIED: "AA contrast and focus rings of the card and the section: NOT measured") → P2 (its states), Z (every state) |
| 6 names free | SUPERSEDED — C-core used them (`ls-plain`, `ls-sched`, `ls-field-chip`, `lsFields…`, `lsSlack`, `data-ls-option`, `data-ls-stands-for`, `data-ls-keep`) |

### C1a (the server's doors) — `lodestar/server.py`
| item | status |
|---|---|
| 1 four form routes | BUILT — `_FORM_ROUTES` (`/onepager/mapping`, `/onepager-compare/{mapping,target,slack}`); `::test_a_schedule_actions_form_route_redirects_to_its_card` (C-core file) |
| 2 landings from a fixed table | BUILT — `_LANDING`, `_FIELDS_LANDING`, `_landing()`; `::test_a_landing_is_one_of_the_fixed_anchors_whatever_the_form_says` |
| 3 `no-store` on the four routes, in the server file's two pins | PARTLY — the C-core file's `Live.press` asserts `no-store`; `test_lodestar_server.py`'s export / hardening pins do not name the four routes (grep: no `mapping`/`lsFieldsPrior` there) → D |
| 4 a GET from another origin (a navigation included: SK8L-01) | NOT — p2_get: a form refusal → 303; then `Sec-Fetch-Site: cross-site, Mode: no-cors, Dest: image` GET `/api/state` → "200 \| carries the refusal sentence: True"; "analyst's next page still shows the sentence: False"; and a cross-site NAVIGATION to `/api/state` or `/export/*` is answered too (SK8L-01: "E1 cross-site NAVIGATE+document GET /api/state -> 200 \| takes sentence: True") → D: answer a foreign navigation on PAGE paths only |
| 5 a repeated JSON key refused | NOT — p1: `{"show":"off","show":"on"}` → "200 state(target,show,change) = (4, True, False)" → D, as CONSISTENCY against a header-less client only (SK8L-04: no browser page can send it — cross-site JSON POST 403, preflight 405) |
| 6 the Windows bind | NOT — `LodestarServer.allow_reuse_address` = 1 (executed), `server_bind` calls `socketserver.TCPServer.server_bind` (3.10 sets `SO_REUSEADDR` whenever the flag is set) → D: `_bind_options(os.name)` at bind time, no `SO_REUSEADDR` and `SO_EXCLUSIVEADDRUSE` on `nt` (SK8L-02, SK8A-03); the Linux second-bind test is a CONTROL, green before and after (SK8L-03) |

### C1b (the script) — `web/static/lodestar_studio.js` — untouched by C-core
| item | status |
|---|---|
| 1 verbs `mapping` `target` `slack` | NOT — `var API = { title: 1, window: 1, today: 1, clear: 1, links: 1, swap: 1, example: 1, risks: 1 };` (the new forms NAVIGATE with scripting on) → S |
| 2 `select[data-ls-auto]` (pointer at once, keyboard on blur / Enter) | NOT (0 `data-ls-auto` on the page: p1) → S |
| 3 queue while busy | NOT — `act()` starts `if (view.busy && action !== "preview") return Promise.resolve(null);` → S |
| 4 swap keeps panels, text, focus | NOT — `swap()` restores focus by id only; 0 `data-ls-focus-next` (p1); the 8 schedule forms carry NO id (p3: "8 \| with an id: 0") → S |
| 5 a drop on a card | NOT; SUPERSEDED in its markup — C-core keeps the card NO drop zone (`upload(form, file)` does `new FormData(form)`: Ccore finding 2). Re-planned: S maps a drop inside `.ls-sched[data-ls-slot]` (the card carries `data-ls-slot=prior`: p3) to its slot's form by a FIXED id table (`lsDrop`, `lsSlotPrior`, `lsSlotCurrent`); the card still carries no `data-ls-drop` |
| 6 the tour only over a slide | NOT — p5: the script's upload answer for an unmapped .mpp is "200 label = 'Schedule loaded: March.xml' kind = unusable"; `maybeAutoTour` fires on `st.label` → the tour opens over an unmapped schedule → S |

### C1c (the page's hygiene)
| item | status |
|---|---|
| 1 `translate="no"` + `<meta name="google" content="notranslate">` on every page | NOT — p1: `<html lang="en" class=no-js data-theme=dark>`; the launch page (`lodestar_launch.py`) and the stopped page (`lodestar_shell.stopped_page`) likewise → P1 |
| 2 every text box `autocomplete=off spellcheck=false writingsuggestions=false` | PARTLY — the target box (`lsTarget`) BUILT; the title box `lsTitle` has `autocomplete=off` only; the palette's `lsPaletteQ` (`lodestar_shell.py`) has `autocomplete=off` only → P1 |
| 3 the script-only controls marked (FIVE: Dismiss too — SK8A-02) | NOT — `data-ls-explain`, `data-ls-data`, `data-ls-full`, `lsPrint` carry no `data-ls-jsonly` (grep) → P1 |
| 4 the DATA drawer shown with scripting off | NOT — `<div class=ls-data id=lsData hidden>`; the css holds only `.no-js .ls-js-only,.no-js [data-ls-jsonly]{display:none!important}` → P1 |
| 5 "Excel layout" | NOT — p1: "'Layout</label>' count: 1 \| 'Excel layout': 0" → P1 |
| 6 colour literals typed by selector | NOT (3 literals today: `rgba(0,0,0,.5)` ×2, `rgba(0,0,0,.45)` ×1, no hex: grep) → P1 |

### C2a (facts, gate) — all BUILT by C-core, kept
`waits_for_fields` (SUPERSEDED placement: `reports/onepager.py`, not `web/onepager_compare.py` — Ccore finding 3), the gate in
`web/onepager_compare.onepager_compare_doc`, `refusal_sentence`, `counts`, `left_out_listed`, `target_name`, `slack_valued`, the
offers, F9 (four table fields: `::test_the_four_fields_every_table_shows_are_refused_as_extras`).

### C2b (the actions) — `web/lodestar_actions.py`
| item | status |
|---|---|
| A1 a replacing schedule keeps its fields / the pair's state | NOT — p1: Timeline mapped, then a second file dropped → "mapping = ('', '') items 0"; the docstring says "passes on neither (not ruled: an open question)" → A |
| A2 table fields refused as extras | BUILT (C-core F9) |
| A3 18 digits | NOT — `_UNIQUE_ID = re.compile(r"[0-9]{1,10}")`; p1: "12345678901" → warn → A (box pattern `{1,10}` at `lodestar_studio.py` → P2) |
| A4 (i) change ON refused across two day lengths | NOT — p1: per_day 480/600, `change=on` → "200 'Change from PRIOR shown.' pass, state = (4, False, True)" → A |
| A4 (ii) OFF always accepted | BUILT — `_slack`; `::test_a_mixed_pair_hides_what_it_cannot_do_and_still_offers_the_way_out` |
| A5 the toast says why nothing shows | NOT — p1: target 999 → "'Driving-slack target set: Unique ID 999.' 'pass'" → A |
| A6 `_SWITCH_WORDS` comment | BUILT (reworded) |
| A7 only `action=clear` clears | BUILT — `::test_only_the_clear_form_clears_the_target`; 3 pins moved by C-core |
| A8 `mapping` keeps / `add=` / `remove=` | BUILT — `_mapping`; `::test_an_extra_field_is_added_and_removed_by_its_own_form_and_keeps_the_others` |
| A9 "selected" in the action's sentence | NOT — `lodestar_actions.py` `" drawn"` in `_mapping`'s toast; pins `test_lodestar_schedule_actions.py:441, :796` → A |
| A10 the log names the kind of ONE change | NOT — p1 labels "PRIOR schedule fields changed"; the C-core file pins `:656` (four after add/remove) and `:1143` → A |

### C5a / C5b (the card) — `web/lodestar_studio.py`
| item | status |
|---|---|
| card frame per slot, selects, counts ("selected"), plain lines (no Text / no Flag field, Excel page / slot / pair lines), waiting main column | BUILT (C5a whole) — `_schedule_card`, `_counts_line`, `_plain_line`, `_waiting` |
| chips: a form each, nameless button "Remove <label>", id by slot + hex of key | BUILT — `lsRm<Suffix>-<hex>` |
| chips: `data-ls-focus-next` | NOT (0 on the page: p1) → S |
| add a field: optgroups, quoted keys, never table fields / chosen | BUILT; `data-ls-auto` NOT (→ S) |
| six chosen → no add, one line | BUILT — `::test_a_seventh_field_is_refused_by_name_and_at_six_the_page_offers_no_add` |
| "Use the PRIOR / CURRENT schedule's fields" (`take-fields`) | NOT (p1: "take-fields 0", "Use the PRIOR 0") → P2 |
| left-out tasks by name, task 0 by reason, cap 100 + rest by reason | BUILT — `_left_out_block`, `left_out_listed`; the CAP has no test (Ccore UNVERIFIED) → P2 |
| what the tables do with an extra the other slot lacks (G34) | NOT → P2 |
| not held: text + one line | PARTLY — BUILT for "restored" (`::test_a_schedule_that_is_not_held_says_it_needs_the_file_again`); "rebuilt" and "let go": no test (Ccore UNVERIFIED) → P2 |
| `SCHEDULE_HELP` says what the card offers; the 64 MB sentence | NOT — p1: "'Yes / No' in page: True \| '64 MB' in page: False" → P2 |
| the print pin covers the left-out names | BUILT — `::test_the_page_only_names_are_not_printed[True|False]` |

### C6 (the driving-slack section)
| item | status |
|---|---|
| under "1 · The two lists"; rendered whatever `kind` | BUILT — `rail_region`, `_slack_section` |
| typed target, `required`, pattern, courtesy only | BUILT (pattern `{1,10}`: → P2 after A3) |
| the PICKER of the rows the CURRENT schedule selects ("Use this task") | NOT → P2 (LAW 1) |
| "Target: Unique ID N — <name>", page-only for a not-drawn target; task 0 by none | BUILT — `::test_a_typed_target_is_named_on_the_page_and_a_name_that_is_not_drawn_never_leaves` |
| clear form | BUILT; `data-ls-focus-next` NOT (→ S) |
| why nothing shows (kinds, no path, notes) | BUILT; the no-path and notes lines have no test (Ccore UNVERIFIED) → P2 |
| switches: words + one nameless button; ON always has its Hide | BUILT — `::test_each_switch_has_its_own_on_and_its_own_off…`, `::test_with_no_target_no_switch_can_be_turned_on_and_a_switch_left_on_can_be_turned_off` |
| two day lengths: Show hidden + one line | BUILT, no test (Ccore UNVERIFIED); and its line reads "PRIOR counts a 8-hour day" (executed: `_day_hours(480)`) → P2 |
| not held / one slot empty / mixed lines | BUILT; restored-pair section and one-empty-slot: no test (Ccore UNVERIFIED) → P2 |
| no section on a page with no schedule; the Timeline's one line | BUILT — `::test_a_page_of_excel_lists_shows_no_card_no_section_and_one_line`, `_SLACK_ON_COMPARE` |
| `SCHEDULE_HELP` clause on driving slack | NOT → P2 |
| swap shows the new CURRENT's reason; undo per step | BUILT by construction (the section reads the documents), no test of its own → P2 |
| answer size for the SSI pair with the section | NOT measured → P2 (the lead's stage-E note: ~6 s and 3.8 MB for a target on a 2,000-item slide) |

### C10 (the whole page) — NOT → Z (with C0's rest)

### B11's V1 / V3 (session 7; the lead RULED V3: a schedule is not "a list" and holds no "rows" — fix where the function can know)
| sentence | where (89e70076) | status → owner |
|---|---|---|
| V1 (i) "… prior and … current row(s) matched by Unique ID" | `reports/onepager_compare.py:723` | NOT → W |
| V1 (ii) "N row(s) run past the date window's edge" | `reports/onepager_compare.py:1721` | NOT → W |
| V1 (iii) "… a matched task had in the prior list" (Compare's DATA caption) | `web/lodestar_studio.py:1182` (p3: on the page: True) | NOT → P1 |
| V3 "Parsed rows —" (Timeline's DATA caption) | `web/lodestar_studio.py:1060` (p3: True) | NOT → P1 |
| V3 "Rows left off the slide — N" (the studio's notice title) | `web/lodestar_studio.py:337` | NOT → P1 |
| V3 "▦ DATA and the Excel list:" (LODESTAR's window notice) | `web/lodestar_studio.py:272` (reads `web/onepager.WINDOW_LEAVES_OFF`; POLARIS²'s `web/onepager.py` is not touched) | NOT → P1 |
| V3 "List cleared." / "Both lists cleared." said of a schedule | `web/lodestar_actions.py:299-301` (p3: "List cleared") | NOT → A |
| V3 `LEFT_OFF_REASON`, `left_off_note` ("the list does not fit one page"), the subtitle's "N rows left off", `legend_chips_note` | `reports/onepager.py` :1959-1983, :3326; callers `reports/onepager.py:3648`, `reports/onepager_compare.py:1955`, `web/onepager_actions._left_off_notes` (:1203 — the WORKBOOK's Notes, not a deck fallback: SK8A-08), AND POLARIS²'s `web/onepager.left_off_notice` (:510), which filters `lay.notes` by EQUALITY with `left_off_note(gone)` (SK8A-01: reworded, the note is filed as an assumption — the reviser's mutant: "2 failed, 1 passed") | NOT → W (W now owns `web/onepager.py` for `left_off_notice` / `LEFT_OFF_LEAD` only) |
| V3 `LEFT_OFF_LEAD` ("The slide cannot hold every row … Every row is still in the data …") | `web/onepager.py:518` (SK8A-01) | NOT → W (the keyword); the studio's call → P2 (7a) |
| V3 `_panel`'s toolbar labels "Data grid — the parsed rows" / "— the compared rows and the change log" / "Export the rows to Excel" said of a schedule | `web/lodestar_studio.py:941` (SK8A-04: Crest-arch's `a2_sched_words.py`, re-run: "'the parsed rows' 2") | NOT → P1 (item 11) |
| LEFT, said of any slot (Excel or schedule): "1 · The two lists", "Clear list", "Choose the PRIOR / CURRENT list", nav "Compare two lists" | not "of a schedule alone" | OUT — listed for stage F (lead question L-f) |
| LEFT, painter files: `reports/pptx.py::left_off_text`, `reports/pdf.py::_ANNEX_HEAD` | stage D2 | OUT |
| B11's V2 (15 surviving census mutants) | — | OUT: stage E (the lead's advice, NEXT-SESSION) |

## (b) The sub-stages that remain (7), their files, their groups

| id | one line | depends on | group |
|---|---|---|---|
| **D** | the server's doors: a GET from another origin (a foreign navigation answered on PAGE paths only — SK8L-01), a repeated JSON key (consistency — SK8L-04), the Windows bind (`_bind_options`, `SO_EXCLUSIVEADDRUSE` — SK8L-02/-03, SK8A-03); the four routes in the server's `no-store` pins | — | G1 |
| **A** | the actions: a replacing schedule keeps its fields (A1), 18 digits (A3), the change refused ON across two day lengths (A4 i), the toast says why (A5), "selected" (A9), the log names the kind (A10), "Schedule cleared" (V3) | — | G1 |
| **P1** | the page's hygiene (C1c whole; FIVE script-only controls, Dismiss the fifth — SK8A-02) and the studio's own V1 / V3 sentences (with `_panel`'s labels — SK8A-04) | — | G1 |
| **S** | the script: three verbs (first value of a repeated name — SK8L-04), auto selects (with their buttons `data-ls-nojs`), the queue (dropped with a word when an upload replaces its slot), the keep (panels, text, focus), a drop on a card, the tour only over a slide; no census word in a new script sentence (SK8A-06) | P1 (css / studio carried in), A | G2 |
| **W** | the reports' V1 / V3 sentences (with `left_off_notice` / `LEFT_OFF_LEAD` — SK8A-01) and B11's census extended over every V1 / V3 sentence | A, P1 | G2 |
| **P2** | the card's and the section's rest: take-fields, the tables' line, `SCHEDULE_HELP`, the PICKER of selected rows (both new forms with ids — SK8A-05), the box at 18 digits, the UNVERIFIED states as tests (one empty slot holds no target — SK8L-05), W's left-off keyword in the studio (7a), AA and focus in four views | A, P1, S, W | G3 |
| **Z** | the whole page, tests only (C10 + C0's rest): states registry, the reader held to a browser, the census per option per state, every visible control, two doors, the surface, print, keyboard, ways out, size. SEAM: Z-a (no browser) \| Z-b (browser) | all | G4 |

**Briefs:** `$B/plan8/briefs/{D,A,P1,S,W,P2,Z}.md` — each ends with the same common block (its source: `briefs/_COMMON-BLOCK.txt`), so each stands alone for a builder who has read COMMON-S8, STAGE-RULES and the CONTRACT parts it names.

**Groups:** G1 {D, A, P1} → G2 {S, W} → G3 {P2} → G4 {Z}. A group's members share no file — re-checked after the revision FROM THE BRIEFS' OWN "You OWN" sections (the planner's `p6_owners.py`
held a copy of the table: SK8A-07): `$B/scratch/Crest-revise/p_owners.py $B/plan8/briefs <tree>` → "problems: 0"; seen red on a planted
clash: "CLASH group 2 src/schedule_forensics/web/onepager.py S W". The one file every source sub-stage WRITES is the tracked archive
`lodestar/LODESTAR.pyz` (the common gate rebuilds it in each worktree: SK8A-07): it is never carried in; the lead rebuilds once per group. The lead carries a group in, rebuilds
the archive, runs the LODESTAR regression set, and names the next group's head.

**Files OWNED (one owner at a time; an arrow is the hand-over between groups):**

| file | owners |
|---|---|
| `src/schedule_forensics/lodestar/server.py`, `tests/lodestar/test_lodestar_server.py` | D |
| `src/schedule_forensics/web/lodestar_actions.py`, `src/schedule_forensics/web/lodestar_schedule.py` (only if A needs it), `tests/lodestar/test_lodestar_schedule_actions.py`, `tests/lodestar/test_lodestar_bounds.py` (pins by name only) | A |
| `tests/lodestar/test_lodestar_studio_schedule_controls.py` (C-core's file) | A → S → P2 |
| `src/schedule_forensics/web/lodestar_shell.py`, `src/schedule_forensics/web/lodestar_launch.py` (its `<html>` / `<head>` only), NEW `tests/lodestar/test_lodestar_page_hygiene.py`, NEW `tests/lodestar/test_lodestar_page_hygiene_browser.py` `tests/reports/test_onepager_schedule_tables.py` (pins by name: `_timeline_drawer(<schedule>)["Parsed rows"]` ×3) | P1 |
| `src/schedule_forensics/web/lodestar_studio.py`, `src/schedule_forensics/web/static/lodestar_studio.css` | P1 → S → P2 |
| `tests/lodestar/test_lodestar_schedule_words.py` (B11's census: its `TABLE` has a REVERSE check, "typed, and carries no sheet word any more", so whoever changes a typed function's words owns it) | P1 → W → P2 |
| `src/schedule_forensics/web/static/lodestar_studio.js`, `tests/lodestar/test_lodestar_studio_browser.py` | S |
| `src/schedule_forensics/reports/onepager_compare.py`, `src/schedule_forensics/reports/onepager.py`, `src/schedule_forensics/web/onepager_actions.py`, `src/schedule_forensics/web/onepager.py` (POLARIS²'s: `left_off_notice` and `LEFT_OFF_LEAD` ONLY — SK8A-01), `tests/reports/test_onepager_schedule_shapes.py` (pins by name) | W |
| `lodestar/LODESTAR.pyz` | every source sub-stage rebuilds it in its OWN worktree as a test artifact; carried in by NOBODY; the LEAD rebuilds (SK8A-07) |
| NEW `tests/lodestar/test_lodestar_schedule_card.py`, NEW `tests/lodestar/test_lodestar_schedule_card_browser.py` | P2 |
| NEW `tests/lodestar/schedule_page.py`, NEW `tests/lodestar/test_lodestar_schedule_page.py`, NEW `tests/lodestar/test_lodestar_schedule_page_browser.py` | Z |

Touched by NOBODY: `tools/**`, `00_REFERENCE_INTAKE/**`, `tests/fixtures/**` (a new `<Project>` there moves the corpus pin `(29, 2141)`),
`docs/**`, `lodestar/README.md`, the installers, `reports/pptx.py`, `reports/pdf.py`, `reports/schedule_slack.py`, `reports/schedule_read.py`,
`reports/session_payload.py`, `web/onepager.py` (POLARIS²'s) BEYOND W's two names, `web/onepager_compare.py`, `web/lodestar_history.py`, POLARIS²'s pages. No
archive member is ADDED (the member count stays 59); each source sub-stage says "REBUILD NEEDED"; the LEAD rebuilds.

**OUT, said once:** ruling 16 in every form (C3, C4, C7, C8, C9 — numbers; waits for the operator's answers and the lead's model);
every painter / layout change (stage D2: the slide draws no slack, progress or extras yet — the section says so); stage E (incl. B11's
V2, B7bfix, ruling 17's edge cases as tests, the ~6 s / 3.8 MB answer on a 2,000-item slide); stage F (README, USER-GUIDE, ADR);
`lodestar/README.md`.

## (c) QC-3 — this plan's load-bearing assumptions, each attacked

| # | assumption | the check that could refute it | RESULT (the printed line) |
|---|---|---|---|
| 1 | the tree judged is the main tree's head | `git -C <main> rev-parse --short HEAD`; `status --short \| wc -l` | HELD — "89e70076", "0" |
| 2 | every NOT above is really not built | p1, p2_get, p5 on the copy (red where the claim "built" would be green) | HELD — every NOT that carries a probe line in (a) was executed (p1, p2_get, p5); the rest by grep, each named |
| 3 | "the tour does not open over an unmapped schedule" (my first reading of p1's `/api/state` label None) | p5: the script's own upload answer | **FELL** — "label = 'Schedule loaded: March.xml' kind = unusable": `label` is the ACTION's outcome, absent from a plain GET. C1b item 6 stands → S |
| 4 | the groups' members share no file | `p6_owners.py` over the table; a planted clash | HELD — "problems: 0"; the mutant: "CLASH group 2 … S W" |
| 5 | S can take a drop on a card with no markup change | p3: the card's tag | HELD — `<details open data-ls-keep class=ls-sched id=lsFieldsPrior data-ls-slot=prior>`; the slot forms `lsDrop` / `lsSlot{Prior,Current}` (grep) |
| 6 | the queue can key on a form's id | p3: the schedule forms of a mapped pair | **FELL** — "8 \| with an id: 0". S gives each schedule form a stable id |
| 7 | the select buttons can hide with scripting on by the page's own convention | grep css | HELD — `.js [data-ls-nojs]{display:none!important}` (css :109); the title form's Apply uses it. Lands WITH S (before S nothing auto-submits) |
| 8 | the picker of SELECTED rows puts no new name on the page | p3: CURRENT's selected items vs the compare page | HELD on the fixture — "selected items: 4 \| names NOT already on the compare page: []" (the DATA drawer names them). Not run on the SSI pair: UNVERIFIED there |
| 9 | an 18-digit target survives the record (Law 2) | grep `reports/session_payload.py` | HELD by reading — the settings cell is `str(target)` (:874, an inline string, not a float) and the restore's `_INT` takes 18 digits (:457). A writes the round-trip test red-first |
| 10 | a test module may import another test module | grep | HELD — `tests/lodestar/test_lodestar_py310.py` does; my probes import the C-core file by bare name (p1-p5 ran) |
| 11 | a browser test cannot block a merge | `.github/workflows/ci.yml` | HELD — `needs: [test, floor, cui-guard, lodestar-py310]` (:446). Every claim that must block lives in a no-browser module |
| 12 | P1's marking of the four controls moves no pin of S's browser file | grep `java_script_enabled` in `test_lodestar_studio_browser.py` | HELD — none (it drives them with scripting on) |
| 13 | no test pins the `<html>` tag or the "Layout" label literally | grep `tests/` | HELD — 0 hits each |
| 14 | V1 / V3 are said today in a schedule-only session (so W's census can be seen red) | p3 | HELD — "'in the prior list': True", "'Parsed rows': True", "List cleared" |
| 15 | `left_off_note` can know the document | read its signature | **FELL** — `left_off_note(left_off: Sequence[str])`: W adds a parameter and changes its callers (`reports/onepager.py`, `reports/onepager_compare.py`, `web/onepager_actions.py:1203`) — all W's |
| 16 | `SCHEDULE_HELP`'s rewording moves pins | grep | HELD (few) — the words census asserts only `".mpp"` and `"MS Project XML"` in it (`test_lodestar_schedule_words.py:1762`) |
| 17 | A10 moves pins in the C-core file | grep the file | HELD — `:656` (four labels after add / remove) and `:1141-1143`; hence A owns that file in G1 |
| 18 | A1 moves no pin of `test_lodestar_bounds.py` | — | **UNVERIFIED** — A attacks it first (A owns the file for moves by name) |
| 19 | the census's reverse check bites a sentence edit | read `test_every_function_that_carries_a_sheet_word_is_typed` | HELD — "typed, and carries no sheet word any more": the census file follows the sentence owner (P1 → W → P2) |
| 20 | Windows refuses a second bind once `SO_REUSEADDR` is unset | — | **UNVERIFIED** (no Windows here): the operator's test build. REVISED: by Microsoft Learn's two tables (read by the reviser) a first bind on a SPECIFIC address with no option refuses a second `SO_REUSEADDR` bind there (ACCESS) for both accounts; D adds `SO_EXCLUSIVEADDRUSE` as the page recommends (SK8L-02, ruled in part) |
| 21 | (SK8L-01) a foreign navigation is harmless | `p_law1.py` re-run | **FELL** — "E1 cross-site NAVIGATE+document GET /api/state -> 200 \| takes sentence: True"; exports download. D answers a foreign navigation on page paths only |
| 22 | (SK8L-03, SK8A-03) D's bind test is red today | `p_law1.py` E6 / E6', `a3_bind.py` re-run | **FELL** — "OSError: 98" with the flag ON and OFF on Linux. D's red is the pure function and a monkeypatched-`nt` socket |
| 23 | (SK8A-01) `left_off_note`'s callers are three | read `web/onepager.py:510`; the reviser's mutant | **FELL** — a fourth reader filters by equality: "2 failed, 1 passed, 23 deselected". W owns `left_off_notice` |
| 24 | (SK8A-02) four controls are dead with scripting off | `a1_nojs_dead.py` re-run | **FELL** — "/onepager visible dead controls: 5" (Dismiss) |
| 25 | (SK8A-04) the V3 table is complete | `a2_sched_words.py` re-run | **FELL** — "'the parsed rows' 2" (`_panel`) → P1 item 11 |
| 26 | (SK8A-05) every schedule form S queues has an id | read P2 items 1, 4 | **FELL** — P2's two new forms had none → `lsTakeForm<Sfx>`, `lsTargetPickForm` |
| 27 | (SK8L-05) a schedule beside an empty slot can hold a target / a switch | `p_empty.py` | **FELL** — "X1 CURRENT only: target -> 303 … slack: [None, (None, False)]"; P2 / Z assert the refusal instead |
| 28 | (Crest-law1, not reached) S's queue cannot outlive an upload | read `upload()` (js :70-84) | **FELL by reading** — it sets the form's `is-busy` only, never `view.busy` → S drops a slot's queued choice with a word |

## (d) UNVERIFIED (carried)

- Windows: the bind (row 20); Microsoft Edge on a loopback page (translate, Find on page's related matches, `writingsuggestions`).
- Row 18 (A1 against the bound's pins). Row 8 on the SSI pair (2,126 tasks). Whether a real `.mpp`'s field keys reach 18-digit Unique IDs.
- The operator's own files (Flag1-Flag20 present or not): "Everything appears to work" (S8-lead 04:45Z) named no file.
- That each sub-stage fits one agent: an estimate (P2 and Z are the largest; Z has a seam).
- C-M1 / C-M2 facts not re-run here beyond the probes named.

- (revision) Windows: `SO_EXCLUSIVEADDRUSE` with no `SO_REUSEADDR` on a 127.0.0.1 bind — by Microsoft's tables only; the operator's
  check settles it. Whether an Edge / Chrome `window.open` from another site sends `Sec-Fetch-Dest: document` exactly as the probes
  forge it (the probes send headers; no foreign page was driven). The S upload/queue race (read, not run). The picker on the SSI pair
  (neither attack reached it). A1 against `test_lodestar_bounds.py` (neither attack reached it). The print checks in a browser.

## (e) Questions

### For the LEAD (default first; the briefs build the default)
- **L-a** With S, the card's selects auto-commit and their buttons become `data-ls-nojs` (the title form's convention) — C-core kept them
  visible only because nothing auto-submitted. Default: `data-ls-nojs`. (Alternative: keep them visible beside an auto select.)
- **L-b** The tour starts by itself over the session's first SLIDE on the Timeline: on an upload, the example, or a live `mapping` call
  whose answer is `kind === "slide"`. Default: build. (Alternative: upload / example only, as today, gated on `kind`.)
- **L-c** C0 and C10 merge into Z, tests only, at the end, with a seam (Z-a no browser \| Z-b browser). Default: one agent; cut at the seam
  if Z-a's notes show the context filling.
- **L-d** V3 phrases said of ANY slot ("1 · The two lists", "Clear list", "Choose the PRIOR list", "Compare two lists") stay. Default: stay;
  stage F lists them.
- **L-e** A3: 18 digits (consistent with the record's `_INT`). Default: build. Note: a TABLE's Unique ID cell is written as a NUMBER
  (`reports/xlsx.py`: `isinstance(value, (int, float))` → `<v>`) — past 15 digits a workbook re-saved by Excel loses digits;
  pre-existing, any task's Unique ID, not A3's. For stage E / F.
- **L-f** The picker's cap (300) and its line ("any other task: type its Unique ID"). Default: 300.
- **L-g** P1's no-script DATA drawer: one CSS rule `.no-js #lsData[hidden]{display:block!important}`. Default: build; P1 looks at the
  main column (seventeen headings scroll inside their box).
- **L-h** The census file's hand-overs (P1 → W → P2); any other sub-stage that needs a `TABLE` entry STOPS and says so. Default: as written.
- **L-i** (SK8L-02) On Windows: unset `SO_REUSEADDR` AND set `SO_EXCLUSIVEADDRUSE` (Microsoft's "All server applications must set
  SO_EXCLUSIVEADDRUSE"), or unset only (the table says that alone refuses a second bind on 127.0.0.1). Default: both — its one cost (a
  port not re-bindable at once after close) is met by `__main__`'s fall-back to `serve(0)`.
- **L-j** (SK8L-01) A foreign NAVIGATION to a page path stays answered (a link from a mail or a document must still open LODESTAR) and
  shows the one-shot sentence in that window — a named limit. Default: as written. (Alternative: answer it but keep the sentence for the
  analyst's own tab — needs a per-request marker: not built.)
- **L-k** (SK8A-01) W may touch POLARIS²'s `web/onepager.py` for `left_off_notice` / `LEFT_OFF_LEAD` only, Excel bytes pinned. Default:
  yes. (Alternative: leave `left_off_note` unchanged for every document and list the reports' left-off sentences for stage D2.)

### For the OPERATOR (plain words; only what is theirs)
- **O-a (the flag).** "LODESTAR draws the tasks a Flag field marks (Flag1 to Flag20). Most of our sample .mpp files have NO Flag field
  set up, so with them LODESTAR draws nothing and says so. In YOUR schedules, how do you mark the tasks that belong on the One-Pager?
  (a) A Flag field (Flag1-Flag20). (b) Another Yes / No field, such as Milestone or Critical. (c) A Text field. (d) We do not mark them
  yet." *Default if unanswered: (a) — your own words; the card says plainly when a file has no Flag field.*
- **O-b (the test build, two checks, five minutes).** "1. Start LODESTAR twice: does the second window open on a DIFFERENT port number?
  2. In the browser you use, on LODESTAR's page: does a 'Translate this page?' bar appear, and does Ctrl+F offer 'related matches'?"
  (Answers settle D's Windows rule and P1's opt-outs; until then both are UNVERIFIED.)

## HOW TO RUN IT (added by the revision)

Every sub-stage: the LEAD makes the worktree, launches the agent with its brief, and, when the agent returns, re-runs the red-then-green
of the named test files itself (the brief's "Red first" names; red on the group's starting head, green on the agent's worktree), then
carries the agent's `src/` and `tests/` changes in — NEVER its `lodestar/LODESTAR.pyz` (SK8A-07) — and, after the group's last carry-in:
`python tools/lodestar/build_lodestar.py` once, `tests/lodestar/test_lodestar_pyz.py`, the 3.10 module
(`LODESTAR_PYTHON310=/root/.local/share/uv/python/cpython-3.10-linux-x86_64-gnu/bin/python3.10 … tests/lodestar/test_lodestar_py310.py`),
then the LODESTAR regression set ONCE PER GROUP:
`python -u -m pytest tests/reports tests/lodestar tests/web/test_monolith_split_contract.py -k "not pdfdetach" -q -p no:cacheprovider`
(environment-only reds as COMMON-S8 names them), and the whole-tree ruff / ruff format / mypy / bandit. Then it names the next group's head.
Worktree command (per sub-stage `<id>`, at the head `<H>` the lead names):
`git -C /home/user/Schedule-Manipulation-Analysis-Tool-Experiment worktree add --detach $B/wt/<id> <H>`.

| group | sub-stage | brief | the lead carries in | the lead re-runs red-then-green (named files) |
|---|---|---|---|---|
| G1 (parallel) | D | `$B/plan8/briefs/D.md` | `server.py`, `test_lodestar_server.py` | `tests/lodestar/test_lodestar_server.py` (the GET / navigation / repeated-key / `_bind_options` tests); LAW 1 item 1 (with SK8L-01's page-path table) by the lead's model |
| G1 | A | `$B/plan8/briefs/A.md` | `lodestar_actions.py` (+ `lodestar_schedule.py` if touched), `test_lodestar_schedule_actions.py`, `test_lodestar_bounds.py` (moves by name), the C-core file | `tests/lodestar/test_lodestar_schedule_actions.py`; `tests/lodestar/test_lodestar_studio_schedule_controls.py` (moved pins); LAW 1 items A1 (the load's sentence), A5 (the toast), A10 (the log label) by the lead's model |
| G1 | P1 | `$B/plan8/briefs/P1.md` | `lodestar_shell.py`, `lodestar_launch.py`, `lodestar_studio.py`, `lodestar_studio.css`, the census file, `test_onepager_schedule_tables.py`, the two NEW hygiene files | `tests/lodestar/test_lodestar_page_hygiene.py`, `tests/lodestar/test_lodestar_schedule_words.py`; (browser) `tests/lodestar/test_lodestar_page_hygiene_browser.py` |
| — | G1's regression set + rebuild | | | head H2 |
| G2 (parallel, from H2) | S | `$B/plan8/briefs/S.md` | `lodestar_studio.js`, `test_lodestar_studio_browser.py`, `lodestar_studio.py` / `.css` (hooks), the C-core file | `tests/lodestar/test_lodestar_studio_schedule_controls.py`; (browser) `tests/lodestar/test_lodestar_studio_browser.py`; `tests/lodestar/test_lodestar_schedule_words.py` held (SK8A-06); LAW 1: the queue's dropped-choice toast by the lead's model |
| G2 | W | `$B/plan8/briefs/W.md` | `reports/onepager.py`, `reports/onepager_compare.py`, `web/onepager_actions.py`, `web/onepager.py` (two names), the census file, `test_onepager_schedule_shapes.py` | `tests/lodestar/test_lodestar_schedule_words.py`; `tests/lodestar/test_lodestar_surface_uid.py` (SK8A-01); `tests/reports/test_record_2_2.py` (tripwire) |
| — | G2's regression set + rebuild (the census now judges S's script too) | | | head H3 |
| G3 (from H3) | P2 | `$B/plan8/briefs/P2.md` | `lodestar_studio.py`, `.css`, the C-core file, the census file, the two NEW card files | `tests/lodestar/test_lodestar_schedule_card.py`, `tests/lodestar/test_lodestar_studio_schedule_controls.py`; (browser) `tests/lodestar/test_lodestar_schedule_card_browser.py`; LAW 1 items 1 and 4 by the lead's model |
| — | G3's regression set + rebuild | | | head H4 |
| G4 (from H4) | Z (Z-a, then Z-b at the seam) | `$B/plan8/briefs/Z.md` | the three NEW Z files | `tests/lodestar/test_lodestar_schedule_page.py`; (browser) `tests/lodestar/test_lodestar_schedule_page_browser.py` |
| — | G4's regression set + rebuild | | | stage C done (ruling 16, the painters, stage E, stage F OUT) |

Browser files run one at a time; a browser red is re-run once alone before it is believed (CI's `browser` job is not in `check`'s `needs`,
so every claim that must block lives in a no-browser file).
