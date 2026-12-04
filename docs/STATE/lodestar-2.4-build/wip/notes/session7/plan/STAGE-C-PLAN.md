# STAGE C — the plan (LODESTAR 2.5.0: the studio — every control, rulings 15 and 16)

Planner C-plan, session 7 (A173), 2026-12-04, written 19:30Z-20:04Z (`date -u`). B = `/tmp/claude-0/s/145695053445/scratchpad/build`.
Authority: `$B/plan/CONTRACT-with-S7-amendments.md` (the operator's ask and rulings 1-18, verbatim; D5 as the lead amended it today).
Read for it, in full: the CONTRACT (1,042 lines), STAGE-RULES.md, NEXT-SESSION.md "Session 6", the four maps `$B/maps/C-M1.md` … `C-M4.md`
(TESTIMONY: what this plan builds on was re-run — section 3 says which), DESIGN-SYSTEM.md §7 and §7c, STAGE-B-PLAN.md (shape), brief B9.
Trees: the maps are of `$B/wt/Cmaps` (detached `0fa9be0a`); the MAIN tree stands at `c86d88c9`; **B11 (the words) is IN FLIGHT** in
`$B/wt/B11` (11 files, +940 / −163 at 19:31Z — `web/lodestar_studio.py`, `web/lodestar_schedule.py`, `web/lodestar_actions.py`, the
script, `reports/onepager*.py`). **Stage C starts from the branch head WITH B11 and B10fix carried in.** Every anchor below is a NAME, never
a line; each sub-stage's first step re-reads its anchors there. Everything in this file is testimony until a sub-stage re-verifies it.

Two facts stored in this repository's memory notes shaped the form, not the content (the lead decides whether they still hold): the operator
asked for instructions "even a 13 year old child could understand" (so the operator's questions in section 5 are in plain words), and the
context wall of a session is small (so each brief stands alone and each agent keeps its notes on disk).

## 0. How stage C runs

- **Eleven sub-stages, C0 … C10, in five waves.** A wave's sub-stages share NO file and may run at the same time, each in its own worktree
  (`$B/wt/C<n>`, detached at the head the lead names); the lead carries each in (its diff applied to the main tree, its named tests on the
  tree and on the tree before it, the archive rebuilt, the whole-tree ruff / format / mypy / bandit) and runs the LODESTAR regression set
  once per wave before the next wave starts. An independent verifier follows each builder (the lead's workflow; builders run at most 3
  mutants, verifiers the campaign).
- **A file is owned by one sub-stage at a time** (the table in section 1). A sub-stage that finds it must touch a file it does not own
  STOPS and says so in its return.
- **Archive bookkeeping.** C3 adds ONE archive member (`reports/schedule_variance.py`) and registers it (`tools/lodestar/build_lodestar.py::
  MODULES`; `tests/lodestar/test_lodestar_pyz.py`'s member census, its `== N` and the count test's NAME — N as it stands that day: #753 may
  move it first). No other sub-stage adds a module or a static file (the card and the section are markup in `web/lodestar_studio.py`, their
  facts pure functions in `web/lodestar_schedule.py`: lead question L12). Every sub-stage that edits an archive member says "REBUILD NEEDED";
  the LEAD rebuilds.
- **The tripwires, in every gate that names them:** `tests/reports/test_record_2_2.py` (B0: an Excel list's eight record carriers and six
  whole exports — it never moves; red = an Excel list's world moved: STOP); `tests/reports/test_onepager_date_runs.py` (2.4.0's census
  pins); `tests/reports/test_deck_fallback_schedule.py` (B5's carrier census: nothing may leave that the rulings keep in);
  `tests/lodestar/test_lodestar_schedule_words.py` when B11 has landed it (no false sentence about a schedule; a new sentence function is
  typed in its table).
- **CI's `browser` job is NOT in `check`'s `needs`** (`.github/workflows/ci.yml`: `needs: [test, floor, cui-guard, lodestar-py310]` —
  re-read today). A red browser proof does not block a merge by itself: every sub-stage with a browser test RUNS it here and prints its
  summary line, and the lead reads the `browser` job of #738 by name.
- **Rendered, not read.** Every sub-stage that changes the page renders its states in the four views (Dark, Bright, High contrast, Console)
  at 1440 × 900 and at 1440 × 2000, with scripting on AND off, into `$B/scratch/C<n>/shots/`, LOOKS at every image (the Read tool), and
  says in its return what it saw. The contrast sweep (C0) is the measured half; the eyes are the other half.

## 1. The sub-stages

| id | does (one line) | covers | depends on | wave |
|---|---|---|---|---|
| C0 | the INSTRUMENTS, tests only: a form reader that posts what a browser with scripting off posts, held to a real one; the page's structural rules; the contrast sweep taught schedule states; the fixture schedules | "by form and by script"; "all four views"; B9 item 5 | B11 in | 1 |
| C1 | the DOORS: four form routes, their landings, the script's three verbs, a swap that keeps an open panel and typed text; the Windows bind | D5 "a working form without scripting"; "the script as an enhancement"; R-L1 (3), (6) | B11 in | 1 |
| C2 | the ACTIONS and the page's FACTS: B9's items 1, 3, 4; the missing backstops; one kind-to-sentence function; the card's and the section's facts as pure functions | B9's five items; ruling 15's backstop; G23's "ONE function"; G51's words (facts) | B11 in | 1 |
| C3 | ruling 16's NUMBER: working time between two instants on a task's own calendar, exact or refused by name; held to the stored variance of every tracked schedule | ruling 16 (the rule) | — (shares no file with B11: may start now) | 1 |
| C4 | the BASIS in the documents: the mapping's fourth key, the item's value, the document's basis, the action's refusals | ruling 16 (mapping, item, document, backstop) | C2, C3 | 2 |
| C5 | the SCHEDULE CARD per slot: swimlane field, include flag, "add a field" chips, the counts, the left-out tasks by name, the lines that stand where an option is hidden | D5 bullet 2; ruling 15 (per slot); G51's words; G35 (page only) | C0, C1, C2 | 2 |
| C6 | the DRIVING-SLACK section on Compare: the target (typed Unique ID, or a row drawn on the slide), its name read back, the two switches, why nothing shows, the lines of a pair that cannot | D5 bullet 3; ruling 15 (per pair); R-L1 as amended; G39, G49 | C5 | 3 |
| C7 | ruling 16 in the shared TABLES: the Timeline's column, Compare's prior / current pair, the comparison as plain data | ruling 16 ("in the tables") | C4 | 3 |
| C8 | ruling 16 in the RECORD (format 4): the twelfth cell, the basis's keys, the Excel carrier, the restore, the deck that lost its record, the released readers run again | ruling 16 ("every export", restore) | C4 | 3 |
| C9 | ruling 16 on the PAGE: the basis picker in the card (its key rides in every other mapping form already: C5's helper), the drawers' columns, its line on an Excel list | ruling 16 (picker, drawers); ruling 15 (the basis) | C6, C7, C8 | 4 |
| C10 | the WHOLE PAGE, tests and findings: every option in every state (control XOR line, and the backstop's answer), every form with scripting off, undo and the log, the two doors, the passive surface, the four views, the sizes | D5 last bullet; rulings 15 and 16 end to end; R-L1 (2) | all | 5 |

**Parallel groups:** {C0, C1, C2, C3} → {C4, C5} → {C6, C7, C8} → C9 → C10. C3 may start before B11 lands.
**The seams:** C2 may be cut "actions | facts"; C8 "the JSON door | the Excel carrier"; C10 "the census | the four views".

### Files owned (→ who inherits)

| file | C0 | C1 | C2 | C3 | C4 | C5 | C6 | C7 | C8 | C9 | C10 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `tests/lodestar/schedule_page.py` (NEW helper), `tests/lodestar/test_lodestar_schedule_page.py` (NEW), `tests/lodestar/test_lodestar_schedule_page_browser.py` (NEW) | own | | | | | own | own | | | own | own |
| `src/schedule_forensics/lodestar/server.py`, `tests/lodestar/test_lodestar_server.py` | | own | | | | | | | | | |
| `src/schedule_forensics/web/static/lodestar_studio.js`, `tests/lodestar/test_lodestar_studio_browser.py` | | own | | | | | | | | | |
| `src/schedule_forensics/web/lodestar_actions.py`, `tests/lodestar/test_lodestar_schedule_actions.py` | | | own | | own | | | | | | |
| `src/schedule_forensics/web/lodestar_schedule.py`, `tests/lodestar/test_lodestar_schedule.py` | | | own | | own | | | | | | |
| `src/schedule_forensics/reports/schedule_read.py` | | | | own (additions) | own (`FieldMapping`) | | | | | | |
| `src/schedule_forensics/reports/schedule_variance.py` (NEW), `tests/reports/test_schedule_variance.py` (NEW), `tools/lodestar/build_lodestar.py`, `tests/lodestar/test_lodestar_pyz.py` | | | | own | | | | | | | |
| `src/schedule_forensics/reports/onepager.py` | | | | | own (the two dataclasses) | | | own (`onepager_tableset`) | | | |
| `tests/reports/test_onepager_schedule_model.py` | | | | | own | | | | | | |
| `src/schedule_forensics/web/lodestar_studio.py`, `src/schedule_forensics/web/static/lodestar_studio.css` | | | | | | own | own | | | own | |
| `src/schedule_forensics/reports/onepager_compare.py`, `tests/reports/test_onepager_schedule_tables.py` | | | | | | | | own | | | |
| `src/schedule_forensics/reports/session_payload.py`, `src/schedule_forensics/web/onepager_actions.py` (ONE sentence), `tests/reports/test_session_payload_schedule.py`, `tests/reports/test_deck_fallback_schedule.py`, `tests/lodestar/test_lodestar_restore_api.py` | | | | | | | | | own | | |

Touched by NOBODY in stage C: `tools/mpxj/**`, `00_REFERENCE_INTAKE/**`, `docs/**`, `lodestar/README.md` (stage F's: section 6), the
installers, `reports/pptx.py`, `reports/pdf.py`, `reports/schedule_slack.py` (the slack's ruler is NOT ruling 16's: section 2),
`web/lodestar_history.py` (nothing new is session state: everything stage C adds lives IN A DOCUMENT, so undo, redo, swap, snapshot,
preview, both cache keys and the record need no new place — `lodestar_history.CONTENT` holds the three slots), POLARIS²'s pages.

## 2. The design, decided (each a default; section 5 says who may reverse it)

### 2.1 R-L1 — AMENDED, not left standing (C-M2's attack held on seven points; the direction is kept)

The plan builds to this text; the lead confirms it (L1):
1. **No per-session key in 2.5.0.** It is the lead's DEFAULT, put to the operator with ONE question (O1). The key stays its own unit after
   2.5.0 — scoped to "another ACCOUNT on this computer", its cookie named by the port, and described as NOT stopping a program of the
   analyst's own account (C-M2 §7, executed: a cookie is kept by host, not by port).
2. **The passive-surface rule** (what a GET shows, leaving no trace) replaces limit (1). While a schedule is held, a page, `/api/state` and
   every export show: (i) what is on the slide and in its tables; (ii) PAGE-ONLY — never in an export, the record, a log label or a
   sentence that leaves — the names of flagged tasks left out (G35), the name of a target that is not drawn (G49) and the labels of the
   schedule's fields in the card's pickers (D5 puts them there; an alias is a field's name, not a task's content); and NEVER a standing
   list of the schedule's tasks. So the target picker is a typed Unique ID — the page then names that ONE task — plus the rows DRAWN on
   the slide, whose names are on it already. D5's "a list of the CURRENT schedule's tasks to pick from" is narrowed to the drawn rows: the
   operator's own words ("pick a target UID that exists in the schedule … even if it is not displayed") are met by the typed Unique ID.
   No search by name in 2.5.0. What a POST can reach (one `mapping` call names every task: C-M2 §3, 1.23 s; a `target` call per
   Unique ID reads that task's name back) is stage B's surface: named in (4), not narrowed here. C10 pins the rule with sentinels.
3. Every response that carries content says `Cache-Control: no-store` — the handler's default, pinned; C1 adds stage C's routes to the pins.
4. **The exposure is named WHOLE**, in plain words, to the operator and in the README / ADR (stage F): while LODESTAR runs, another program
   on this computer — or another person signed in to it — can read the page and every export, read any field of a loaded .mpp, change the
   slide and its marking, and stop LODESTAR. Nothing reaches the network; no web page can do any of it. `lodestar/README.md`'s "It serves
   its pages only to this computer's own browser" is FALSE (2.2.1 … 2.4.0 and HEAD) and is corrected in 2.5.0.
5. Every text box stage C adds carries `autocomplete=off spellcheck=false` (Edge sends typed text to Microsoft by default: C-M2 §8).
6. Windows: LODESTAR's socket sets `SO_REUSEADDR`, and Microsoft documents that a second bind then SUCCEEDS there, from another account
   too. C1 stops setting it on Windows (L7); UNVERIFIED until the operator's test build starts LODESTAR twice.

### 2.2 Ruling 15 — hidden, with one plain line; the action stays the backstop

- The census of options is C-M4 §1 (per slot; per pair; the basis): C5, C6 and C9 build its rows, C10 tests EVERY row — in each state
  the page shows the control XOR its one line, and the action asked anyway answers by name.
- Nothing hangs on the page's `kind`: fields are chosen and a target is set while the page is `unusable` or `empty` (C-M4 fact 0.3).
- The line has a class of its OWN (`ls-plain`) — re-using `ls-slot-info` or `ls-file-sub` reddens 15 tests that expect ONE per slot
  (C-M1 §5, its scratch-copy run).
- One control survives a hidden section: "Clear the target", wherever a document still holds one (G39; D5).
- Backstops C2 ADDS, because the maps found none: "show the change" turned ON in a pair whose files count a day differently (accepted
  today, every cell "—"); a target no file holds, a summary, an undated or an inactive task ("set" with a green toast today — it stays
  SET, G13's kinds are not errors, but the toast and the section say why nothing shows); a `target` call that carries no target field
  (it CLEARS today: 2.4); the basis (C4: today a `basis` field is ignored in silence).

### 2.3 Ruling 16 — the rule C-M3's experiment supports, and what this plan measured on top of it

- **Whose number.** Every stored `<FinishVariance>` in the corpus is the CONVERTER's (MPXJ's) own calculation, not MS Project's (C-M3 F-1:
  three executed proofs). So "equal to the file's stored value" proves agreement with the converter — the same converter every .mpp
  LODESTAR reads passes through — and is TESTIMONY about MS Project. Nothing on this machine speaks for MS Project: the ADR says so, and
  the operator is asked for a ten-minute check (O2). Until then the claim "as MS Project's Finish Variance" is UNVERIFIED.
- **The calendar: the TASK's own, else the project's** — amending D5's "the file's project calendar" (the lead's words, not the
  operator's). Measured today (`q4_projcal.py`): of 9,259 stored values the task's calendar reproduces 9,259 to the minute and the project
  calendar 8,794 — all 465 misses are tasks on a calendar of their own (14.00 d against 32.94 d on Hard_File_updated3 Unique ID 94).
- **The count: the file's own working times, to the second, exact or refused BY ROW** (`q1_rules.py`, `q2_rowlevel.py`):
  `schedule_slack._Ruler` is NOT it (3 silent misses: a one-block calendar, a calendar whose days differ). The count reads each weekday's
  own hours and each dated day's own hours; a row is refused, by name, only when its span meets what the count cannot know — a work week
  (`workweek`), a recurring exception with no dated entry inside its period (`recurring`), a calendar that names a base calendar
  (`derived`), a working day with no readable time (`times`). On the corpus: 9,259 shown, 0 refused, 9,259 equal to the minute, 9,256
  equal as shown (the 3: the converter truncates a double to tenths of a minute at a hundredth's edge).
  WHAT FELL HERE: this plan's first rule, "refuse a calendar that carries a recurring exception", refuses 7,203 of the 9,259 rows for
  nothing — the converter writes every occurrence as a dated entry too (228 of 228 occurrences found).
- **The figure shown:** working days of the file's DECLARED day (`display()`'s day — `declared_minutes_per_day or minutes_per_day`, G35's
  day, NOT the slack's `per_day`), two decimals half-up (G18), zero as `0.00` (G40's rule); in a drawer written as a slack VALUE is
  (`_days`: a negative with U+2212, NO plus sign — positive is later, as in MS Project), in Excel a plain number; missing (the task
  stores no such date) or refused: an em dash in a drawer and an EMPTY cell in Excel — never 0, never the stored element.
- **Its carrier: a number of its own** (L3) — `FieldMapping.basis` (the fourth key), `OnePagerItem.variance_days`,
  `OnePagerDoc.basis` (key, label, day, notes), one table column per side that NAMES its unit, a twelfth cell in the record's values row
  (still inside `RESTORE_COLUMNS = 13`; format 4 is unreleased, so no reader in the field breaks). Executed in a sandbox copy: the three
  new fields at their defaults turn ONE test red in B's seven files ("1 failed, 208 passed": the exact-field-list pin, which moves by
  name) and leave B0's byte pins green.
- **On Compare (the SAFE default; O3):** each side's own variance — "Prior …" from the PRIOR file, "Current …" from the CURRENT file, paired
  by the CURRENT slot's basis key as the extras are (G34); the prior's cell is missing where PRIOR's mapping names another basis. NO change
  column: it is a number nobody asked for, and across two day lengths it would mix units.
- **Not painted on the slide (the SAFE default; O4):** ruling 16 names "the tables and every export", and DESIGN-SYSTEM §7c rules "no
  variance run" beside a shape. The PowerPoint and the PDF carry it in their record (as slack with the switch off: G38); the Excel export
  and the DATA drawer show it. Stage D2 draws nothing for it.
- **Offered:** every field of kind `date` the file carries, but Finish itself (33 on the largest file); hidden on an Excel list and on a
  schedule that is not held, each with its line.

### 2.4 The controls (how every one is a working form)

- **No checkbox, anywhere.** The server keeps the FIRST value of a repeated field, the script the LAST (C-M1 §2, both halves executed;
  re-run here for the server: `show=off&show=on` leaves the switch off). Every on / off control is ONE submit button carrying ONE field —
  the state is said in words beside it ("Driving slack: shown" · [Hide]) — or a `<select>`. C0 makes the trap impossible by construction:
  no form of any page may carry two successful controls of one name.
- **Every mapping form carries the WHOLE mapping** (re-run here: a form that sent one field left `FieldMapping('', '', ('std:Start',))`
  and 0 drawn rows). ONE helper renders the hidden inputs — `slot`, `lane`, `include`, `extra1…N` and ANY other key the mapping holds (`basis`,
  the day C4 lands it), less the key the form's own control carries (a hidden twin of a control is the checkbox trap again); a structural
  test walks `dataclasses.fields(FieldMapping)`, so a key added later that a form does not carry is red by name.
- **A card is a SIBLING of its slot's upload form, never inside it** (re-run here in Chromium: a `<form>` inside a `<form>` is dropped —
  its select and button then belong to the upload form).
- **Only "Clear the target" may clear it.** Executed here: a `target` call that carries NO target field clears a set target, as a blank
  one does ("Driving-slack target cleared."). So C2 makes an ABSENT field a refusal by name (a PRESENT, empty one still clears — the
  switches' own rule: absent keeps); and on the page the typed box is `required`, and the list of drawn rows has no empty option and no
  auto-submit (its button is always shown) — a form that sets can never clear by accident.
- **Without scripting** the slide is not painted and the DATA drawer cannot open (C-M1 §3): whatever a control needs read — the counts,
  the left-out names, the target and why no slack shows — is server-rendered in the rail. A form post lands on its own card (C1's
  landings), not at the top of the page.
- **With scripting** a `select[data-ls-auto]` submits its form on change; the answer swaps the rail; C1 makes the swap keep an open
  `details[data-ls-keep]` and unsent text in an `input[data-ls-keep]`.
- **No new key of `/api/state`**, no growth of its `loaded` object (an exact pin), no new session attribute.

### 2.5 B9's five open items (C-M4 §3)

1. A schedule dropped on a slot that held a schedule document starts from THAT document's mapping where this file carries its fields, else
   from the other slot's; the pair's state from the other slot's document when it holds one, else from the document replaced (L4). Without
   it the Timeline's fields are chosen again every month, and a target beside an Excel list is lost with the file.
2. The switches in a mixed pair stay refused — it is the backstop ruling 15 needs. KEEP.
3. Unique ID, Name, Start and Finish are refused as extras in the ACTION too, by name (they double three table headings), and never offered.
4. A Unique ID of up to 18 digits can be targeted (ten today: a task the reader draws could not be).
5. No checkbox (2.4).

## 3. QC-3 — this plan's load-bearing assumptions, each attacked TODAY

Probes and outputs: `$B/scratch/C-plan/` (`q1_rules.py` … `q7_noscript_capture.py`, each with its `.out`; the sandbox `sbx/src`). Each ran as
`cd $B/wt/Cmaps && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$B/wt/Cmaps/src python -u <probe>` and asserts the import path; `git status
--short` in the worktree was empty after each. "Carried" = a mapper executed it today and this planner did not run it again.

| # | assumption | the check that could refute it | RESULT |
|---|---|---|---|
| 1 | the stored `<FinishVariance>` is MS Project's own figure, so matching it is parity | C-M3's Java probes over the 29 tracked .mpp | **FELL (carried)** — the converter reads none and calculates all 17,402. The oracle is the converter; MS Project is O2 |
| 2 | D5: the variance counts on the PROJECT calendar | `q4_projcal.py`: both rules against the 9,259 stored values | **FELL** — project calendar 8,794; the task's own 9,259. 666 rows sit on a calendar of their own, 201 of them agree by chance |
| 3 | the slack's ruler (`schedule_slack._Ruler`) can count it | `q1_rules.py`, R1 | **FELL** — 9,256 of 9,259: 2 on "24 Hours" (31,140 for 30,720 minutes), 1 on a calendar whose days differ (+3,060) |
| 4 | (this plan's first rule) exact-or-refused by CALENDAR feature | `q1_rules.py`, R2 / R3 | **FELL** — a calendar "with a recurring exception" carries 7,203 of the 9,259 rows; refusing it shows 2,056 |
| 5 | the full count with ROW-level refusals is exact on the corpus | `q2_rowlevel.py` | HELD — shown 9,259, refused 0, minute-equal 9,259, equal as shown 9,256; 228 of 228 recurring occurrences have a dated entry |
| 6 | no stored element means zero | `q4_projcal.py` | HELD — 828 of 828 such tasks (in files that store one somewhere) count to zero; C-M3 counts 985 of 985 by its own file rule |
| 7 | a working-time block the corpus does not hold (a work week inside a span, a derived calendar, a day with no times, an unexpanded recurrence) is counted right | none here: no fixture, no MS Project | **UNVERIFIED** — so C3 REFUSES each by name and builds nothing on it |
| 8 | the three new model fields at their defaults leave an Excel list's world and B's tests alone | sandbox `sbx/src`; seven test files | HELD — "1 failed, 208 passed in 44.98s"; the one red is `test_onepager_schedule_model.py::test_an_excel_lists_document_and_items_are_what_they_were` (moves by name). Not run: the whole suite |
| 9 | the reader may keep a calendar's full working times without moving its differential with the product | `tests/reports/test_schedule_read.py` read | HELD by READING — calendars are compared through `_calendar_fields`, a named tuple; `sr.Schedule(` is built in one place. C3 runs the file |
| 10 | four form routes are all the server needs: the actions take a plain form | `q3_forms.py`: 404 × 4 today; the routes put in `_FORM_ROUTES` in memory | HELD — 303 × 4, four log steps ("PRIOR schedule fields changed" … "Driving slack shown") |
| 11 | the mapping body is the whole mapping | `q3_forms.py` | HELD — one field sent: `FieldMapping('', '', ('std:Start',))`, 0 drawn; one undo: 5 drawn. (And `std:Start` was ACCEPTED as an extra: item 3) |
| 12 | the server keeps the first of a repeated field | `q3_forms.py` | HELD — `show=off&show=on` leaves it off; one field `show=on` turns it on. The script's LAST value: carried (C-M1 p04, p11) |
| 13 | a card may stand inside the slot's `<form>` | `q5_nested.py`, Chromium | **FELL** — the inner form is dropped: its select and button post to `/onepager-compare/upload` |
| 14 | every pin this plan names exists under that name | a grep of 28 names in the worktree | HELD — 0 missing |
| 15 | a NEW browser test module is run by CI with no workflow edit, and blocks a merge | `tools/browser_modules.py`, `ci.yml` read | HALF — the census is computed (a new `test_*.py` with `.chromium.launch(` joins it); but `browser` is not in `check`'s `needs` |
| 16 | the tree stands still while the plan is written | `git log`, `git -C $B/wt/B11 diff --stat` | **FELL** — main is `c86d88c9`; B11 is rewriting the functions C2, C5 and C6 build on. Anchors are names; C3 alone shares no file with B11 |
| 17 | re-using the slot's line class for the "one plain line" is free | C-M1's nine mutants on a scratch copy | **FELL (carried)** — 10 + 5 tests red. A class of its own reddens none; so do a new section, four routes, `accept` |
| 18 | GET alone shows exactly the slide today | C-M2 `p3_extract.py` | HELD (carried) — 0 of 200 undrawn names. Stage C widens it ON PURPOSE by 2.1 (2)(ii) and C10 pins the new line |
| 19 | a list of every task in the rail is affordable | C-M4 p05 / p08 | **FELL (carried)** — +125-170 KB on EVERY answer at 2,126 tasks, 15-18 MB and 1.7 s a swap at the cap |
| 20 | the existing tests can judge the new controls | `_Forms` and the sweep read | **FELL** — `_form_for` wants ONE form per action (a card has several); the sweep never loads a schedule. C0 first |
| 21 | undo, redo and swap need no new place | `lodestar_history.CONTENT` read; `q3_forms.py`'s undo | HELD — everything new lives in a document. Swap and redo of the NEW keys: C4's tests |
| 22 | each sub-stage fits one context | none executable | UNVERIFIED — an estimate. Heaviest reads: C5 / C6 / C9 (`web/lodestar_studio.py`, 1,880 lines before B11, by function, never whole); C8 (`reports/session_payload.py`, 1,223). C2, C8 and C10 carry a seam |
| 23 | Windows refuses a second bind once `SO_REUSEADDR` is not set | Microsoft's page (C-M2 §4) | UNVERIFIED — read, not run; the operator's test build settles it |
| 24 | (this plan's own, found while attacking its briefs) a form that SETS the target cannot clear it | `q6_absent_target.py`: a `target` call with no target field, and a blank one, on a pair that holds target 4 | **FELL** — both answer "Driving-slack target cleared." A "set" button pressed on an empty box, or a list left on a placeholder, would clear. C2 refuses an absent field; C6's box is `required`, its list has no empty option |
| 25 | C0's instrument is buildable: one page load, scripting off, yields what a browser posts for every form and button | `q7_noscript_capture.py`: Chromium, `java_script_enabled=False`, every POST intercepted and answered 204 | HELD — `show=on&show=off&lane=a&action=apply`, then `…&action=clear`; the page stayed. (The checked box with its hidden twin, and the pressed button's own pair: what `_Forms` cannot model) |

What fell, in one line each: the oracle (1); D5's calendar (2); the slack's ruler (3); THIS PLAN'S OWN — its first refusal rule (4), its
first card placement (13) and a "set" form that could clear the target (24); the free re-use of a class (17); a task list in the rail
(19); the standing instruments (20); a still tree (16). No sub-stage builds on a row marked UNVERIFIED without refusing by name (7),
flagging it for the test build (23) or carrying a seam (22).

## 4. D5, rulings 15 and 16, "Stage C owes" — every sentence, and who builds it

| the contract's sentence | built by |
|---|---|
| D5: a list slot takes .xlsx, .mpp and .xml, by the bytes; 64 MB | BUILT (B8, B11's `accept`); C10 re-checks on the page |
| D5: the card — swimlane field (Text1–Text30, alias first), include flag (Flag1–Flag20) | C5 (the offer is the reader's `text_fields` / `flag_fields`, never called until now) |
| D5: "add a field" (standard fields the file carries, then custom) with removable chips; at most six (G7) | C5; the four table fields refused in C2 |
| D5: one line of counts (flagged, drawn, left out by name) | C5 from C2's facts — "selected", not "drawn" (the slide may still leave rows OFF: C-M4 §2.6) |
| D5: one mapping PER slot; a second schedule starts from the other slot's where the same fields exist | BUILT (B9); C5 shows each slot's OWN labels; C2 item 1 adds the replaced document's |
| D5: the DRIVING SLACK section — target, "show driving slack", "show the change from PRIOR" | C6 |
| D5: "a typed Unique ID with a list … to pick from; it need not be on the slide, though its name then never leaves" | C6, under 2.1 (2): typed ID + the DRAWN rows; the name read back on the page only (C2's fact) |
| D5 / ruling 15: with an Excel list on either slot the controls are HIDDEN and ONE plain line stands in their place | C6 (pair), C5 (slot), C9 (basis); C10 the census |
| D5: save the clearing of a target a schedule document still holds | C6 |
| D5: matching falls back to today's rules | BUILT (unchanged) |
| D5: swap keeps the target and re-checks it | BUILT (B9); C6 shows the new CURRENT's reason |
| D5: the actions keep refusing by name as the backstop | BUILT (B9) + C2's additions (the change across two day lengths, a target call with no target, the four table fields as extras) + C4's (the basis) |
| D5 / ruling 16: the delta basis, in the tables and every export | C3 (rule) → C4 (documents) → C7 (tables) ‖ C8 (record, exports, restore) → C9 (page) |
| D5: every control a working form without scripting | C1 (routes), C5 / C6 / C9 (forms), C0 + C10 (the proof) |
| D5: every action undoable and named in the session log | BUILT for the three actions (B9); C4 for the basis; C10 walks every form |
| ruling 15: "one short line says what loading a .mpp would add" | C5 / C6 / C9 — the proposals are C-M4 §1's; B11's census judges them |
| G51's words: "Unique ID 0 — the project summary task", never "(no name)", never the Title | C2 (the grouping fact: the `project` reason first) + C5 (the renderer); `tests/reports/test_schedule_task0.py` HOLDS |
| "Stage C owes": the form routes, the script, all four views | C1; every page sub-stage |
| "Stage C owes": the target picker waits on the lead's Law-1 ruling | 2.1 — amended; L1 |
| B9's open items 1-5 | C2 (1, 3, 4), kept (2), C0 + C6 (5) |

## 5. The open questions

### For the LEAD (a design choice, one place each; the default is what the briefs build)
- **L1** R-L1 as amended in 2.1 — confirm, or name the limit to change. Default: as written.
- **L2** Ruling 16 counts on the TASK's own calendar, else the project's (D5 said the project's). Default: the task's — one function.
- **L3** Ruling 16's carrier: a number of its own (field, column, twelfth cell) — or one of the six extras (cheaper: no record or table pin
  moves; but a TEXT cell, a slot taken, and D2 would draw it beside the item). Default: its own.
- **L4** B9 item 1: a replacing schedule starts from the replaced document's fields, then the other slot's. Default: build.
- **L5** The offer stays Text1–Text30 / Flag1–Flag20 (the operator's words) though 20 of the 27 real .mpp define no Flag field and 9 no
  Text field (C-M4 §1.1) — or the include also offers MS Project's own Yes / No fields (Milestone, Critical, Summary, Active: the action
  already takes them). Default: the narrow offer, with its line ("… Set a flag in MS Project and load the file again.").
- **L6** Extras on Compare stay per slot, the card saying what the tables show ("Shown only for fields CURRENT also shows.") — or "add a
  field" changes both slots in one step. Default: per slot.
- **L7** C1 stops setting `SO_REUSEADDR` on Windows (one class attribute). Default: build it; UNVERIFIED until the test build.
- **L8** Three backstops B9 did not have: "show the change" refused, turned ON, where the two files count a day differently; a `target`
  call with no target field refused (it clears today); a target no file holds stays set and the toast says why nothing shows. Default:
  build all three (B9's pins that move, by name, are in C2's return).
- **L9** A pair with fields chosen on ONE schedule draws "N removed" (B11's finding F-A). Default: C changes no comparison; the unmapped
  schedule's card offers ONE button, "Use the PRIOR schedule's fields" (a mapping form filled from the other slot — no new action).
- **L10** The left-out words' renderer is C5's (B11's brief claims the sentence): one owner. Default: C5 writes, B11's census judges.
- **L11** Caps: 100 left-out tasks named per card (the rest counted by reason); 300 drawn rows in the target's list. Default: those.
- **L12** The card's and the section's markup stay in `web/lodestar_studio.py` (about +500 lines) — or a new page module (four
  registrations). Default: stay.

### For the OPERATOR (plain words; only what is theirs)
- **O1 — who else uses this computer?** "While LODESTAR is open, is this computer ever used by a second person who is signed in, or
  reached by remote desktop?" (a) No, it is mine alone. (b) Yes, sometimes. (c) I am not sure. *We recommend answering (a) or (b) as it
  is: 2.5.0 ships either way without a lock on its pages, and its README will say plainly what another program on the same computer can
  do. If (b) or (c), a lock is the next unit after 2.5.0.*
- **O2 — a ten-minute check in MS Project** (it decides whether "Finish minus Baseline Finish" here is the SAME number as MS Project's
  Finish Variance). "Open `Hard_File_updated3.mpp` in MS Project, show the columns Unique ID, Baseline Finish, Finish and Finish Variance,
  and tell us what Finish Variance says for Unique ID 94 and Unique ID 14 — and what it shows for any task that has no baseline." We
  expect 32.94 days and 119.63 days if MS Project counts on the task's own calendar, 14 days and 27.63 days if it counts on the project's.
  (a) I will check before 2.5.0 ships. (b) Ship it as built and say in the README it was not checked against MS Project. (c) Hold this
  one feature for a later version. *We recommend (a).*
- **O3 — on the Compare page, what should the new figure show?** (a) One column for last month's file and one for this month's.
  (b) Those two and the change between them. (c) This month's only. *We recommend (a).*
- **O4 — should the new figure also be drawn on the slide?** (a) No: it is in the on-screen table and the Excel export, and travels
  inside the PowerPoint and PDF so a restore brings it back. (b) Yes, beside each item. *We recommend (a): your ruling said "tables and
  every export", and the slide has no room to spare.*
- **O5 — a task with no baseline date:** (a) show a dash. (b) show 0, if that is what MS Project shows (O2 will tell). *We recommend (a):
  LODESTAR never makes up a figure.*

## 6. What stage C leaves

- **To D2:** the slack run and the legend entry (the switches change the documents and the record in C; nothing is painted until D2);
  nothing for ruling 16 unless O4 is answered (b).
- **Not built, on purpose:** a per-slot clear on Compare (D5 does not ask for one; G23 says what it would leave); a search of tasks by
  name; a change column for ruling 16; a count of how many tasks carry each offered field.
- **To E:** the half-mapped pair (L9) if the lead rules the page should wait; the ~10 s layout under the session lock at ~4,000 drawn
  rows (a wrong flag selects thousands: the card's counts line is the only warning); headed browsers, Edge, Firefox; MS Project's own XML.
- **To F (the README, the USER-GUIDE, the ADR):** `lodestar/README.md`'s false sentence (2.1 (4)) and the exposure in plain words; ruling
  16's sentence — counted on each task's own calendar, in days of the file's declared day, agreeing with the converter's figure on 9,259
  of 9,259 tracked values to the minute, NOT yet checked against MS Project (or O2's result); the four refusal kinds; R-L1 as ruled; what
  fell (section 3); every UNVERIFIED below.
- **To the operator's test build:** start LODESTAR twice (L7); O2's check; a real .mpp with no Flag field (L5's line read by its reader).

## 7. UNVERIFIED (carried unless a sub-stage settles it)

- MS Project's own Finish Variance: its calendar, its cell with no baseline, its rounding, the unit of its own XML element (O2).
- Every calendar form the corpus lacks inside a counted span (row 7): refused by name, never counted.
- A day length declared apart from the project calendar's: no fixture has one; C3 builds a twin, whose expected value is arithmetic.
- Windows and macOS: the bind (row 23), every browser but headless Chromium, Edge's writing assistance on a loopback page.
- B11's final words and function names (in flight); #753's effect on the archive's member count.
- The script's last-value rule and the pin experiment (C-M1), the GET surface and the browser cache (C-M2), the converter's bytecode
  (C-M3), the sizes at 2,126 / 20,000 / 200,000 tasks (C-M4): each executed by its mapper today, none re-run by this planner.
- That each sub-stage fits one context (row 22).
