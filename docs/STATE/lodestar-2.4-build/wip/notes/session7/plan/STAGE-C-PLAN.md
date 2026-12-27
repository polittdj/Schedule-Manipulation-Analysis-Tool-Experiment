# STAGE C — the plan (LODESTAR 2.5.0: the studio — every control, rulings 15 and 16) — AS REVISED AFTER ITS ATTACK

Planner C-plan, session 7 (A173), 2026-12-04, 19:30Z-20:04Z. **Attacked 20:06Z-21:09Z by three skeptics (law1, law2, arch: 37 findings);
revised 21:11Z-21:59Z by the reviser C-revise, who ruled on every finding after running or reading it again: `$B/plan/REVISION-C.md`
(37 accepted, 0 refuted). This file and the briefs are the REVISED text; "(SKCn-nn)" marks what an attack changed, "(reviser)" what the
reviser added.** B = `/tmp/claude-0/s/145695053445/scratchpad/build`.
Authority: `$B/plan/CONTRACT-with-S7-amendments.md` (the operator's ask and rulings 1-18, verbatim; D5 as the lead amended it today).
Read for it, in full: the CONTRACT (1,042 lines), STAGE-RULES.md, NEXT-SESSION.md "Session 6", the four maps `$B/maps/C-M1.md` … `C-M4.md`
(TESTIMONY), DESIGN-SYSTEM.md §7 and §7c, STAGE-B-PLAN.md (shape), brief B9; by the reviser also the three attacks and `notes/S7-lead.md`.
Trees: the maps and the attacks are of `$B/wt/Cmaps` (detached `0fa9be0a`); the MAIN tree stands at `9c7c25f4` (B10fix `c912b3e9` and
B11 `9c7c25f4` carried in at 21:07Z / 21:09Z); **B11fix and B7bfix (wave 6) are IN FLIGHT. Stage C starts from the head the lead names,
with them in.** Every anchor below is a NAME, never a line (the reviser found each on main: REVISION-C §5); each sub-stage's first step
re-reads its anchors in its own worktree. Everything in this file is testimony until a sub-stage re-verifies it.

Two facts stored in this repository's memory notes shaped the form, not the content (the lead decides whether they still hold): the
operator asked for instructions "even a 13 year old child could understand" (so the operator's questions in section 5 are in plain
words), and the context wall of a session is small (so each brief stands alone, each agent keeps its notes on disk, and each page
sub-stage has a stated picture budget: SKC3-12).

## 0. How stage C runs

- **Fifteen sub-stages in six groups.** A group's sub-stages share NO file and may run at the same time, each in its own worktree
  (`$B/wt/<id>`, detached at the head the lead names); the lead carries each in (its diff applied to the main tree, its named tests on
  the tree and on the tree before it, the archive rebuilt, the whole-tree ruff / format / mypy / bandit) and runs the LODESTAR regression
  set once per group before the next starts. An independent verifier follows each builder (builders run at most 3 mutants, verifiers
  the campaign). **C2a → C2b run back to back in ONE worktree** inside group 1 (C2b starts when C2a is verified there).
- **A file is owned by one sub-stage at a time** (the table in section 1). A sub-stage that finds it must touch a file it does not own
  STOPS and says so in its return.
- **Archive bookkeeping.** C3 adds ONE archive member (`reports/schedule_variance.py`) and registers it (`tools/lodestar/build_lodestar.py::
  MODULES`; `tests/lodestar/test_lodestar_pyz.py`'s member census, its `== N` and the count test's NAME — 59 on main today, read by the
  reviser; #753 may move it first). No other sub-stage adds a module or a static file. Every sub-stage that edits an archive member says
  "REBUILD NEEDED"; the LEAD rebuilds.
- **The tripwires, in every gate that names them:** `tests/reports/test_record_2_2.py` (B0: an Excel list's eight record carriers and six
  whole exports — it never moves; red = an Excel list's world moved: STOP); `tests/reports/test_onepager_date_runs.py` (2.4.0's census
  pins); `tests/reports/test_deck_fallback_schedule.py` (B5's carrier census); `tests/lodestar/test_lodestar_schedule_words.py` (B11's
  census, on main since `9c7c25f4`: no false sentence about a schedule — it reads the SOURCE too: section 3, row 53).
- **CI's `browser` job is NOT in `check`'s `needs`** (`.github/workflows/ci.yml`: `needs: [test, floor, cui-guard, lodestar-py310]`). A red
  browser proof does not block a merge by itself: every sub-stage with a browser test RUNS it here and prints its summary line, the lead
  reads the `browser` job of #738 by name — and **a claim that must block a merge is tested in a module with NO browser** (C1c's static
  tests are in one for that reason).
- **Rendered, not read — within a budget (SKC3-01, SKC3-12).** With scripting OFF a page has ONE view (the server writes `data-theme=dark`;
  only the script reads the saved view — executed): scripting off is rendered and swept in Dark ONLY; the four views are a scripting-on
  matter. Each page sub-stage SAVES, per state it lists: four views at 1440 × 900 with scripting on, Dark at 1440 × 2000 (the whole rail),
  Dark with scripting off, and — for its densest state — Dark at 1152 × 720; and LOOKS (the Read tool) at no more than 2 × (states) + 4 of
  them: each state once in Dark with scripting on and once with it off, the three other views of its densest state, and the 1152 × 720
  picture. Every saved image is judged by C0's sweep (the measured half) and by the VERIFIER, who starts with an empty context.

## 1. The sub-stages

| id | does (one line) | covers | depends on | group |
|---|---|---|---|---|
| C0 | the INSTRUMENTS, tests only: a form reader held to a real browser with scripting off; the page's structural rules; the sweep taught schedule states and the view it is in; the fixture schedules with every sentinel | "by form and by script"; "all four views"; B9 item 5 | B11fix in | 1 |
| C1a | the SERVER's doors: four form routes and their landings; a GET from another origin never reads nor takes the one-shot sentence; a JSON body that repeats a field refused; the Windows bind | D5 "a working form without scripting"; R-L1 (3), (4), (6) | B11fix in | 1 |
| C1b | the SCRIPT: three verbs; a select that commits a keyboard change on blur or Enter; a submission made while busy QUEUED; a swap that keeps open panels, unsent text and focus; a drop on a card; the tour only over a slide | "the script as an enhancement" | B11fix in | 1 |
| C1c | the PAGE's hygiene: the browser opt-outs (translate, writing suggestions); with scripting off the four script-only controls hidden and the tables SHOWN; "Excel layout" | R-L1 (5); D5 "every control a working form" (what is no form is not shown) | B11fix in | 1 |
| C2a | the page's FACTS and the pair's GATE: one kind-to-sentence function; the card's and the section's facts as pure functions; the four table fields refused as extras; no comparison while a schedule waits for its fields | G23's "ONE function"; G51's words (facts); B9 item 3; B11's hand-over | B11fix in | 1 |
| C2b | the ACTIONS: B9's items 1 and 4; `mapping` keeps what a body does not name, `add` / `remove`; only `action=clear` clears a target; OFF always accepted; the backstops; "selected"; the log names the kind of change | B9's items; ruling 15's backstop | C2a (same worktree) | 1 |
| C3 | ruling 16's NUMBER: working time between two instants on a task's calendar — exact or refused by row, SHOWN only where the two candidate rules agree; held to the converter's stored figure in its own unit | ruling 16 (the rule) | — (shares no file with B11fix: may start now) | 1 |
| C4 | the BASIS in the documents: the mapping's fourth key, the item's figure, the document's basis, the action's refusals | ruling 16 (mapping, item, document, backstop) | C2b, C3 | 2 |
| C5a | the SCHEDULE CARD, part 1: its frame per slot, the swimlane and flag selects, the counts, the lines that stand where an option is hidden, the main column of a schedule that waits | D5 bullet 2 (fields, counts); ruling 15 (per slot, per page) | C0, C1a, C1b, C1c, C2b | 2 |
| C5b | the SCHEDULE CARD, part 2: "add a field" and its chips, the left-out tasks by name, what a schedule that is not held still shows, "use the PRIOR schedule's fields", the help's words | D5 bullet 2 (extras, left out); G51's words; G35 (page only) | C5a | 3 |
| C6 | the DRIVING-SLACK section on Compare: the target (typed, or a selected row), its name read back, the two switches — ON always has its way off —, why nothing shows, the lines of a pair that cannot | D5 bullet 3; ruling 15 (per pair); R-L1 (2); G39, G49 | C5b | 4 |
| C7 | ruling 16 in the shared TABLES: the Timeline's column, Compare's column per side — each headed by its OWN basis —, the comparison as plain data; an extra paired on key AND label | ruling 16 ("in the tables") | C4 | 3 |
| C8 | ruling 16 in the RECORD (format 4): the twelfth cell, the basis's keys, the Excel carrier, the restore and every refusal a record from outside needs, the released readers run again | ruling 16 ("every export", restore) | C4 | 3 |
| C9 | ruling 16 on the PAGE: the basis picker in the card, what the figure IS in one line, the drawers' columns | ruling 16 (picker, drawers); ruling 15 (the basis) | C6, C7, C8 | 5 |
| C10 | the WHOLE PAGE, tests and findings: every option in every state (control XOR line, ON and OFF apart), every visible control with scripting off, the two doors, the passive AND the POST surface, print, the keyboard, the four views, the sizes | D5 last bullet; rulings 15 and 16 end to end; R-L1 (2), (7) | all | 6 |

**Parallel groups:** {C0, C1a, C1b, C1c, C2a → C2b, C3} → {C4, C5a} → {C5b, C7, C8} → C6 → C9 → C10. C3 may start before B11fix lands.
Seven sub-stages share group 1 on four cores: the lead staggers them (one heavy process an agent).
**The seams left:** C8 "the JSON door | the Excel carrier"; C10 "the census | the browser".
**BEFORE group 2 starts the lead has the operator's answers to O3 and O5** (they reverse red-first tests of C4, C7, C8: SKC3-15); O2 flips
one constant of C3 whenever it comes; O1, O4 and O6 before stage D2 / F.

### Files owned (→ who inherits)

| file | owners, in order |
|---|---|
| `tests/lodestar/schedule_page.py` (NEW helper), `tests/lodestar/test_lodestar_schedule_page.py` (NEW), `tests/lodestar/test_lodestar_schedule_page_browser.py` (NEW) | C0 → C5a → C5b → C6 → C9 → C10 |
| `src/schedule_forensics/lodestar/server.py`, `tests/lodestar/test_lodestar_server.py` | C1a |
| `src/schedule_forensics/web/static/lodestar_studio.js`, `tests/lodestar/test_lodestar_studio_browser.py` | C1b |
| `src/schedule_forensics/web/lodestar_shell.py` (the `<html>` tag and `<head>` only), `tests/lodestar/test_lodestar_page_hygiene.py` (NEW, no browser), `tests/lodestar/test_lodestar_page_hygiene_browser.py` (NEW) | C1c |
| `src/schedule_forensics/web/lodestar_studio.py`, `src/schedule_forensics/web/static/lodestar_studio.css` | C1c → C5a → C5b → C6 → C9 |
| `src/schedule_forensics/web/lodestar_schedule.py`, `tests/lodestar/test_lodestar_schedule.py` | C2a → C4 |
| `src/schedule_forensics/web/onepager_compare.py` (`onepager_compare_doc` and one predicate beside it), `tests/lodestar/test_lodestar_pair_waits.py` (NEW) | C2a |
| `src/schedule_forensics/web/onepager_actions.py` | C2a (`_no_compare_slide` only) → C8 (the deck fallback's ONE sentence) |
| `src/schedule_forensics/web/lodestar_actions.py`, `tests/lodestar/test_lodestar_schedule_actions.py` | C2b → C4 |
| `src/schedule_forensics/reports/schedule_read.py` | C3 (additions) → C4 (`FieldMapping`) |
| `src/schedule_forensics/reports/schedule_variance.py` (NEW), `tests/reports/test_schedule_variance.py` (NEW), `tests/reports/variance_twins.py` (NEW helper: converter-written files as bytes), `tools/lodestar/build_lodestar.py`, `tests/lodestar/test_lodestar_pyz.py` | C3 |
| `src/schedule_forensics/reports/onepager.py` | C4 (the two dataclasses) → C7 (`onepager_tableset`) |
| `tests/reports/test_onepager_schedule_model.py` | C4 |
| `src/schedule_forensics/reports/onepager_compare.py`, `tests/reports/test_onepager_schedule_tables.py` | C7 |
| `src/schedule_forensics/reports/session_payload.py`, `tests/reports/test_session_payload_schedule.py`, `tests/reports/test_deck_fallback_schedule.py`, `tests/lodestar/test_lodestar_restore_api.py` | C8 |

Touched by NOBODY in stage C: `tools/mpxj/**`, `00_REFERENCE_INTAKE/**`, `tests/fixtures/**` (a new `<Project>` file there moves exact
corpus pins: `tests/lodestar/test_lodestar_schedule.py` holds `(len(CORPUS), total) == (29, 2141)` — reviser), `docs/**`,
`lodestar/README.md` (stage F's), the installers, `reports/pptx.py`, `reports/pdf.py`, `reports/schedule_slack.py` (the slack's ruler is
NOT ruling 16's), `web/lodestar_history.py` (nothing new is session state: everything stage C adds lives IN A DOCUMENT), `tests/lodestar/
test_lodestar_bounds.py`, `tests/lodestar/test_lodestar_schedule_words.py` (B11's census reads the SOURCE too: a function whose
literal holds "row", "column", "sheet", "skipped" or "usable" must be typed in its `TABLE` — so stage C's lines are written without
those words; the one named exception is an entry for a sentence about an EXCEL list, said in the return, merged by the lead where two
sub-stages of a group each add one), POLARIS²'s pages.

## 2. The design, decided (each a default; section 5 says who may reverse it)

### 2.1 R-L1 — AMENDED, then attacked (C-M2's seven points; SKC1-01, -03, -04, -07, -09)

The plan builds to this text; the lead confirms it (L1):
1. **No per-session key in 2.5.0.** It is the lead's DEFAULT; the operator is ASKED TO ACCEPT IT (O1: no record shows they ever did —
   C-M2 §9.1). The key stays its own unit after 2.5.0 — scoped to "another ACCOUNT on this computer", its cookie named by the port, and
   described as NOT stopping a program of the analyst's own account.
2. **The passive-surface rule** (what a GET shows, leaving no trace). While a schedule is held, a page, `/api/state` and every export
   show: (i) what is on the slide and in its tables; (ii) PAGE-ONLY — never in an export, the record, a log label, a sentence that leaves
   or A PRINT — the names of flagged tasks left out (G35), the name of a target that is not drawn (G49) and the labels of the schedule's
   fields in the card's pickers; and NEVER a standing list of the schedule's tasks. So the target picker is a typed Unique ID — the page
   then names that ONE task — plus the rows the CURRENT schedule SELECTS, whose names leave with the slide already (drawn, or left off
   by name: G50). D5's "a list of the
   CURRENT schedule's tasks to pick from" is narrowed to those rows: the operator's own words ("pick a target UID that exists in the
   schedule … even if it is not displayed") are met by the typed Unique ID, and O1 tells the operator so. No search by name in 2.5.0.
   **What a POST reaches is WIDENED by stage C, by two readers, and the plan says so (SKC1-03, executed):** today one `mapping` call names
   only the tasks `select()` can draw — never an inactive, an undated or a reversed task — and NO call reads back the name of a target
   that is not drawn. The card's left-out list names those three classes (100 a card), and the target's read-back names ANY task but
   task 0, one call each. Both are in (4); C10 pins, with sentinels, which names a client with no browser header can put on a page —
   and which it never can: the Title and the eight other properties G35 lists, the project Name, a task's Notes, a value of a field
   nobody selected.
3. Every response that carries content says `Cache-Control: no-store` — the handler's default, pinned; C1a adds stage C's routes to the pins.
4. **The exposure is named WHOLE**, in plain words, to the operator and in the README / ADR (stage F): while LODESTAR runs, another
   program on this computer — or another person signed in to it — can read the page and every export, read any field and any task's name
   of a loaded .mpp, LOAD A FILE OF ITS OWN (LODESTAR reads it, and hands a native .mpp to the converter under your account), change the
   slide and its marking, make LODESTAR drop the one sentence it owed you after a click, and stop LODESTAR. **LODESTAR itself sends nothing
   to any network. Your BROWSER has features of its own that can send what a page shows or what you type** — in Microsoft Edge: Find on
   page's "related matches" (on by default: Microsoft's own page, read today), Translate, writing assistance, its assistant sidebar —
   turn them off for LODESTAR, or open it in an InPrivate window (SKC1-01). A web page of ANOTHER origin can neither read LODESTAR's pages
   nor change anything, and — once C1a lands — cannot take that one sentence either (SKC1-04). `lodestar/README.md`'s "It serves its pages
   only to this computer's own browser" is FALSE (2.2.1 … 2.4.0 and HEAD) and is corrected in 2.5.0.
5. **The page opts out wherever the web has an opt-out (C1c):** every page says `translate="no"` and `<meta name="google"
   content="notranslate">`; every text box carries `autocomplete=off spellcheck=false writingsuggestions=false`. Whether Edge honours
   each on a loopback page is UNVERIFIED (no Edge here): O6 and the operator's test build.
6. Windows: LODESTAR's socket sets `SO_REUSEADDR`, and Microsoft documents that a second bind then SUCCEEDS there, from another account
   too. C1a stops setting it on Windows (L7); UNVERIFIED until the test build starts LODESTAR twice. Also UNVERIFIED, for the same build:
   LODESTAR listens on `127.0.0.1` only while its Host gate admits `localhost:<port>` — where `localhost` also means `::1`, a browser
   told "localhost" may reach another program (SKC1-09; LODESTAR itself never prints "localhost").
7. **The print door (SKC1-07):** the page-only names are not printed — true today by ONE stylesheet rule no test named; C5a pins it
   (scripting on and off) and no new class may declare `visibility`.

### 2.2 Ruling 15 — hidden, with one plain line; the action stays the backstop

- The census of options is C-M4 §1 (per slot; per pair; the basis): C5a, C5b, C6 and C9 build its rows, C10 tests EVERY row — in each
  state the page shows the control XOR its one line, and the action asked anyway answers by name.
- **What is hidden is the control that turns an option ON or SETS it. What turns it OFF or CLEARS it is shown wherever a document still
  holds the state (SKC1-02 / SKC3-07, executed: two states with no way out were reachable with no refused step).** A switch that is ON
  keeps its words and its one [Hide] button beside the line that says why nothing shows — in a mixed pair, with no target, across two day
  lengths; "Clear the target" stands wherever a document holds one (G39; D5). C10's census has TWO rows per switch.
- Nothing hangs on the page's `kind`: fields are chosen and a target is set while the page is `unusable` or `empty` (C-M4 fact 0.3).
- **One line, not three (SKC3-08, measured: +186 to +216 px on every page view of an analyst who loads only Excel lists).** A page that
  holds NO schedule and at least one Excel list says it ONCE, under the lists: "Load a .mpp to choose its fields, measure each Finish
  from a date you pick and see driving slack." The per-slot and per-pair lines stand only on a page that holds a schedule, where they
  explain a difference between the slots. An empty page says nothing new: its invitation (B11's) stands.
- The line has a class of its OWN, `ls-plain`; the card's is `ls-sched` and a chip's `ls-field-chip` — `ls-card` and `ls-chip` are TAKEN
  on main (SKC3-10; the reviser's grep), and re-using `ls-slot-info` / `ls-file-sub` reddens 15 tests. **Hooks C10 reads (fixed now, so
  its table is never read off the page it judges):** every control stage C adds carries `data-ls-option="lane | include | add | remove |
  basis | target-set | target-clear | show-on | show-off | change-on | change-off | take-fields"`; every plain line
  `data-ls-stands-for="<the options it stands for, space-separated>"`.
- Backstops stage C ADDS (C2b; C4 for the basis): "show the change" turned ON in a pair whose files count a day differently; a `target`
  call that is absent or empty WITHOUT `action=clear` (it CLEARS today); a target no file holds, a summary, an undated or an inactive
  task stays SET (G13's kinds are not errors) and the toast and the section say why nothing shows; the basis (today a `basis` field is
  ignored in silence). A switch turned OFF is accepted wherever a document holds the state (L8).

### 2.3 Ruling 16 — whose number, which rows, what unit (SKC2-01 … -10)

- **Whose number.** Every stored `<FinishVariance>` in the corpus is the CONVERTER's (MPXJ's) own calculation, not MS Project's (C-M3
  F-1). "Equal to the file's stored value" proves agreement with the converter and is TESTIMONY about MS Project. Nothing on this
  machine speaks for MS Project's variance (the law2 skeptic searched 779 tracked files by bytes: `attack-law2.md`, "HELD"); the operator is asked
  for a fifteen-minute check (O2). Until then "as MS Project's Finish Variance" is UNVERIFIED and no sentence of the page claims it.
- **The count: the file's own working times, to the second, exact or refused BY ROW.** `schedule_slack._Ruler` is NOT it (3 silent
  misses). A row is refused, by name, when its span meets what the count cannot know: a work week (`workweek`); a recurring exception
  ANY of whose dates inside the span has no dated entry of that calendar, or whose type the count cannot expand, or whose `Occurrences`
  disagrees with the dates its rule gives (`recurring` — the MEASURED rule: SKC2-09 showed the plan's wording, "no dated entry inside its
  period", passing 2.00 d for 1.00 d; SKC2-10 found four exceptions described two ways); a calendar that names a base calendar the file
  defines (`derived`); a working day with no readable time, or a weekday the calendar does not declare (`times`).
- **SHOWN only where the two candidate rules agree (SKC2-03 — the plan's own rule 7 applied to itself).** The task's own calendar
  reproduces the converter on 9,259 of 9,259 stored rows; the project calendar (D5's words) on 8,794. Which of the two MS Project prints
  is exactly what nobody here can check — and on the two rows the plan first offered the operator MS Project's own stored Duration is
  NOT the task-calendar count (the project calendar's on one, neither rule's on the other: SKC2-02). So: a figure is shown where the task has no calendar of its own, or where both calendars count
  its span the same; the other rows are refused as `own_calendar` ("their figure is not shown until it is checked against MS Project").
  A task whose duration is ELAPSED and whose span is not zero is refused as `elapsed` (26.50 working days or 37.21 elapsed days on the
  one such task of the corpus: nobody knows which MS Project prints). On the corpus (the reviser's `r1`, with C-M3's count): **8,778
  shown, 465 `own_calendar`, 5 `elapsed`, 11 `recurring`, none twice.** ONE constant holds the policy (`agree` | `task` | `project`);
  O2's answer flips it and only ever ADDS rows (L2). A file that declares NO day length has no figure at all (`day`: the converter
  divides by 480 where this reader's fallback would divide by the calendar's day — SKC2-06).
- **The oracle's unit (SKC2-01).** The stored element is the converter's figure in the file's default duration unit × a FIXED 480
  (days) or 2,400 (weeks) × 10, truncated toward zero — tenths of a minute ONLY where the declared day is 480, which is every file of
  the corpus (19 of 19 that store one: `DurationFormat` 7, `MinutesPerDay` 480). C3 compares in that unit (`count ÷ declared day × 4,800`
  against the element: equal, or one toward zero — 80 rows, counted), asserts the population's unit facts, and holds the divisor to
  converter-written twins (declared 600 on a 480 calendar: 0.80; declared 480 on a 600 calendar: 1.25) instead of arithmetic of its own.
- **The figure shown:** working days of the file's DECLARED day (`declared_minutes_per_day`; NOT the slack's `per_day`), two decimals
  half-up (G18 — LODESTAR's own rounding: 197 of the 9,259 rows are exact ties, unchecked against MS Project; SKC2-07), zero as `0.00`
  (G40); in a drawer written as a slack VALUE is (`_days`: a negative with U+2212, NO plus sign — positive is later), in Excel a plain
  number; missing (the task stores no such date) or refused: an em dash in a drawer and an EMPTY cell in Excel — never 0 (O5).
- **Its carrier: a number of its own** (L3) — `FieldMapping.basis` (the fourth key), `OnePagerItem.variance_days`, `OnePagerDoc.basis`
  (key, label, day, notes), one table column per side that NAMES its unit, a twelfth cell in the record's values row (still inside
  `RESTORE_COLUMNS = 13`; held again by the law2 skeptic's `p11`). The three fields at their defaults turn ONE test red in fourteen files
  ("1 failed, 910 passed, 1 skipped": the exact-field-list pin, which moves by name) and leave B0's byte pins green.
- **On Compare (the SAFE default; O3):** a column per side that holds a basis — "Prior finish minus <PRIOR's label> (working days)",
  "Current finish minus <CURRENT's label> (working days)" — **each headed by its OWN document's label (SKC2-04, executed on the pairing
  the tree already has: one field id under two aliases put PRIOR's value under CURRENT's name; for ruling 16 the heading IS the number's
  definition).** No pairing by key, so no empty cell for "another basis". NO change column. Where the two files declare different days,
  or a file's declared day differs from its project calendar's (the slack's), ONE note names every day in play (SKC2-05).
- **Not painted on the slide (the SAFE default; O4):** DESIGN-SYSTEM §7c rules "no variance run" beside a shape. Under this default the
  PowerPoint and the PDF CARRY the figure in their record and SHOW none (as slack with the switch off: G38); the Excel export and the
  DATA drawer show it. Ruling 16's words are "shows … in the tables and every export": O4 puts exactly that to the operator.
- **Offered:** every field of kind `date` the file carries, but Finish itself (33 on the largest file); hidden on an Excel list and on a
  schedule that is not held. Only (Baseline Finish → Finish) and (Baseline Start → Start) have any oracle; the figure is counted between
  the TIMES the two dates hold, so two rows that print the same date can show a figure (35 of 10,409 under Baseline Finish): the card
  says so in one line (SKC2-08).

### 2.4 The controls (how every one is a working form)

- **No checkbox, anywhere.** The form door keeps the FIRST value of a repeated field, the script the LAST, and the JSON door the LAST
  too until C1a makes it refuse a repeated key by name (SKC1-08). **A one-button control is a form with its field(s) HIDDEN and ONE
  nameless submit button whose accessible name says what it acts on** ("Hide driving slack", "Remove Phase (Text2)") — so it does not
  ride on `SubmitEvent.submitter` (SKC3-16 h, simulated) and two buttons never read alike (SKC3-03) — or it is a `<select>`. C0 makes the
  checkbox trap impossible by construction: no form carries two successful controls of one name; no control uses `form=`.
- **`mapping` keeps what a body does not name (SKC3-14 option b; L13).** The plan first made every mapping form carry the WHOLE mapping
  through one helper; the attack showed that design is a snapshot (a form drawn before another change undoes it in silence) on top of
  three hazards the plan already fenced one at a time. Now the ACTION takes the switches' rule: a field that is ABSENT is kept, PRESENT
  sets, present and empty clears; one extra is added or removed by key (`add=` / `remove=`). A form sends `slot` and only what its
  control changes; there is no hidden mapping and no hidden twin. MEASURED by the reviser with the rule in memory: 427 of 427 existing
  tests in ten files stay green. NOT attacked by a skeptic: C2b attacks it first (B11's words file, the browser files).
- **A card is a SIBLING of its slot's upload form, never inside it** (a `<form>` inside a `<form>` is dropped: executed) — and it
  carries `data-ls-drop=<slot>`, so a file dropped on the card lands in its slot (SKC3-13, executed: today it is refused).
- **Only `action=clear` clears the target (SKC3-04).** "Set" and "clear" posted the SAME bytes, parted by the browser's `required`
  alone — which a hand-made request, `form.submit()` and the plan's own form reader do not run. Now a `target` that is absent or empty
  without `action=clear` is refused by name; the box's `required` and its pattern (`\s*[0-9]{1,18}\s*`: what the action takes — SKC3-16 a)
  are a courtesy; the list of selected rows has no empty option.
- **Without scripting** there is ONE view; the slide is not painted; **the TABLES are shown** (one stylesheet rule opens the drawer that
  is already in the document — SKC3-06: without it ruling 16's figure stood nowhere on a no-script page); a control that needs the script
  is not shown (`data-ls-jsonly`, the page's standing convention). What a control needs read — the counts, the left-out names, the target
  and why no slack shows — is server-rendered in the rail. A form post lands on its own card (C1a's landings). A post that changes
  nothing answers with the page and no word (L15).
- **With scripting** a `select[data-ls-auto]` commits a POINTER choice at once and a KEYBOARD change on blur or Enter (SKC3-02: an
  arrow key was an undo step); a submission made while another call is in flight is QUEUED — the latest per form — never dropped; the
  swap keeps each `details[data-ls-keep]` as the analyst left it, unsent text in an `input[data-ls-keep]`, and FOCUS: on the same id, or
  on the neighbour the pressed control names (`data-ls-focus-next`) when it is gone (SKC3-03). Every control has a stable `id`.
- **The rail's order (SKC3-16 d):** the driving-slack section stands directly under "1 · The two lists"; each card is a
  `<details open data-ls-keep>` whose summary is its counts line.
- **No new key of `/api/state`**, no growth of its `loaded` object (an exact pin), no new session attribute.

### 2.5 B9's five open items (C-M4 §3)

1. A schedule dropped on a slot that held a schedule document starts from THAT document's mapping where this file carries its fields, else
   from the other slot's; the pair's state from the other slot's document when it holds one, else from the document replaced (L4).
   (`test_a_second_schedule_starts_from_the_other_slots_mapping_where_its_fields_exist` MOVES BY NAME for it — SKC3-17, executed.)
2. The switches in a mixed pair: turned ON, refused — the backstop ruling 15 needs. Turned OFF, ACCEPTED (L8; today both are refused,
   which leaves a state no control could empty).
3. Unique ID, Name, Start and Finish are refused as extras in the ACTION too, by name, and never offered.
4. A Unique ID of up to 18 digits can be targeted (ten today).
5. No checkbox (2.4).

### 2.6 What B11 handed to stage C (the lead's note of 21:11Z; reviser)

- **A half-mapped pair is not compared (L9).** Run again today on `wt/Cmaps`: fields chosen on PRIOR only → the page is a slide that says
  "0 slipped … 4 removed", and the PowerPoint, the PDF and the Excel export all leave saying so. Nothing was removed: CURRENT has no
  fields yet. C2a makes the pair's comparison wait while a slot's schedule has no fields chosen and draws nothing (ONE gate:
  `web/onepager_compare.py::onepager_compare_doc`; a deck's schedule with rows drawn and no fields known still compares; a schedule
  whose chosen flag marks no task still compares — that IS a comparison). While it waits the pair is compared as two schedules with no
  fields are today: the page is not a slide and says which slot waits; the PowerPoint and the PDF answer that sentence; the WORKBOOK is
  still written — B4 pins that an unmapped pair's round-trips — with no compared row in it (section 3, row 50).
- **An unmapped schedule's main column points at its card** — never at the template, the example or the Excel help (C5a).

## 3. QC-3 — this plan's load-bearing assumptions, each attacked

Rows 1-25 are the PLANNER's (probes: `$B/scratch/C-plan/`, each run against `wt/Cmaps`). Rows 26-55 are what the ATTACK and the reviser
added (probes: `$B/scratch/skc-law1/`, `skc-law2/`, `skc-arch/`; every one run AGAIN by the reviser, outputs under
`$B/scratch/C-revise/rerun/`; the reviser's own under `$B/scratch/C-revise/`). "Carried" = a mapper executed it and nobody since ran it again.

| # | assumption | the check that could refute it | RESULT |
|---|---|---|---|
| 1 | the stored `<FinishVariance>` is MS Project's own figure, so matching it is parity | C-M3's Java probes over the 29 tracked .mpp | **FELL (carried)** — the converter reads none and calculates all 17,402. The oracle is the converter; MS Project is O2 |
| 2 | D5: the variance counts on the PROJECT calendar | `q4_projcal.py` | **FELL** — project calendar 8,794; the task's own 9,259 |
| 3 | the slack's ruler (`schedule_slack._Ruler`) can count it | `q1_rules.py`, R1 | **FELL** — 9,256 of 9,259 |
| 4 | (the plan's first rule) exact-or-refused by CALENDAR feature | `q1_rules.py`, R2 / R3 | **FELL** — refuses 7,203 of 9,259 rows for nothing |
| 5 | the full count with ROW-level refusals is exact on the corpus | `q2_rowlevel.py`; again `p04_census.py` (law2), `p16` in the oracle's own unit | HELD — 9,259 of 9,259 (Finish), 8,588 of 8,588 (Start), equal or one unit toward zero. **But see rows 27-30: exact for the CONVERTER's rule is not the rule to SHOW** |
| 6 | no stored element means zero | `q4_projcal.py`; `p16` | HELD — 828 of 828 (Finish), 1,499 of 1,499 (Start) |
| 7 | a working-time form the corpus does not hold is counted right | none: no fixture, no MS Project | **UNVERIFIED** — C3 REFUSES each by name (`p05_shapes.py`: `derived`, `times`, `workweek` refuse nothing on the corpus and are exercised only by C3's twins) |
| 8 | the three new model fields at their defaults leave an Excel list's world and B's tests alone | the planner's sandbox; the law2 skeptic's `sbxB` at C4's placement, fourteen files | HELD — "1 failed, 910 passed, 1 skipped in 248.88s"; the one red moves by name |
| 9 | the reader may keep a calendar's full working times without moving its differential with the product | `tests/reports/test_schedule_read.py` read | HELD by READING. C3 runs the file |
| 10 | four form routes are all the server needs | `q3_forms.py` | HELD — 303 × 4, four log steps |
| 11 | the mapping body is the whole mapping | `q3_forms.py` | HELD as a fact of TODAY's action — and REPLACED as a design: row 45 |
| 12 | the server keeps the first of a repeated field | `q3_forms.py`; `p2_hidden_vs_refused.py` C (law1) | HALF — the FORM door does; the JSON door keeps the LAST (row 35) |
| 13 | a card may stand inside the slot's `<form>` | `q5_nested.py`, Chromium | **FELL** — the inner form is dropped |
| 14 | every pin this plan names exists under that name | the planner's grep; `p34_names.py` (arch): 245 names | HELD — 0 stale |
| 15 | a NEW browser test module is run by CI and blocks a merge | `tools/browser_modules.py`, `ci.yml` read | HALF — it is run; `browser` is not in `check`'s `needs` |
| 16 | the tree stands still while the plan is written | `git log` | **FELL, three times** — for the planner, for the arch skeptic (21:08Z), for the reviser (main moved to `9c7c25f4`; B11fix in flight) |
| 17 | re-using the slot's line class for the "one plain line" is free | C-M1's nine mutants | **FELL (carried)** — 10 + 5 tests red |
| 18 | GET alone shows exactly the slide today | C-M2 `p3_extract.py` | HELD (carried). Stage C widens it ON PURPOSE by 2.1 (2)(ii) |
| 19 | a list of every task in the rail is affordable | C-M4 p05 / p08 | **FELL (carried)** |
| 20 | the existing tests can judge the new controls | `_Forms` and the sweep read | **FELL** — C0 first |
| 21 | undo, redo and swap need no new place | `lodestar_history.CONTENT` read | HELD. Its PRICE is row 51 |
| 22 | each sub-stage fits one context | arithmetic (SKC3-12): C5 was asked for 144 pictures | **FELL as written** — a picture budget (section 0); C1, C2 and C5 cut. Still an estimate |
| 23 | Windows refuses a second bind once `SO_REUSEADDR` is not set | Microsoft's page | UNVERIFIED — the operator's test build |
| 24 | a form that SETS the target cannot clear it | `q6_absent_target.py`; then `p04_required_noop.py` (arch) | **FELL TWICE** — the planner's fix (`required`) is the browser's alone: the reader's body for the set form IS the clear's. Now `action=clear` (row 41) |
| 25 | C0's instrument is buildable | `q7_noscript_capture.py`; `p27_c0_instrument.py` (arch) | HELD — with two rules to add: a disabled button cannot be pressed (the header's Redo), a `required` box left empty posts nothing |
| 26 | the stored element is tenths of a minute (C3's brief) | `J1Unit.java` + `p03_unit_on_twins.py` (law2) | **FELL** — days × 4,800: red on five of ten converter-written files where LODESTAR's figure is right |
| 27 | showing every row on the task's calendar is the safe default | `q4_projcal.py` again; `p09_o2_rows.py`; the reviser's `r1` | **FELL** — 465 shown figures hang on a rule nobody verified, by up to 140.8 days. Shown only where the two rules agree: 8,778 |
| 28 | O2's two rows tell the two rules apart | `p04`, `p08`, `p09`, `J3Cached.java` (law2) | **FELL** — both of UID 14's figures are exact ties; MS Project's own Duration is the PROJECT-calendar count on UID 94 and the count of neither rule on UID 14. O2 asks seven cells |
| 29 | `recurring`: "no dated entry inside its period" is the rule that was measured | `p14_recurring_hole.py` (law2) | **FELL** — one unrelated dated day off inside the period lets an unexpanded recurrence through: 2.00 d for 1.00 d |
| 30 | every recurring exception of the corpus is described one way | `p12`, `p13`, `p13b` (law2) | **FELL** — four say `Occurrences` 8 and carry nine dates; 11 compared rows cross one. Refused; O2 asks |
| 31 | a file's day is "declared, else the calendar's" | `J2Default.java` (law2) | **FELL** — the converter divides by 480 where no day is declared. No figure for such a file |
| 32 | pairing PRIOR's figure by CURRENT's key puts it under a true heading | `p10_pair_by_key.py` (law2) | **FELL** — one field id, two aliases: PRIOR's value under CURRENT's name. Each column takes its own label |
| 33 | "Nothing reaches the network" | Microsoft's page, read twice (law1; the reviser); `p4_static.py` | **FELL** as a sentence about the BROWSER — LODESTAR sends nothing; Edge's Find on page sends a page's text by default. Whether on a loopback page: UNVERIFIED |
| 34 | the target's read-back and "every task by POST" are stage B's surface | `p1_post_surface.py` (law1) | **FELL** — stage C creates the read-back and reaches three classes of names no call reaches today |
| 35 | a hand-made request is answered truthfully at both doors | `p2_hidden_vs_refused.py` C (law1) | **FELL** — `show` off AND on: off by form, on by JSON |
| 36 | "no web page can do any of it" | `p3_browser.py` B (law1), Chromium | **FELL in one particular** — another origin's `<img>` cannot read the answer and still takes the one-shot sentence a no-script refusal travels in |
| 37 | the page-only names cannot leave by the Print button | `p3a_print_redfirst.py` (law1) | HELD — by one rule no test named. Pinned |
| 38 | C0's escaping sentinel can fail | `p4_static.py` B-D (law1) | **FELL** — "Area & Team" passes an escape that leaves quotes alone; an unquoted `value=std:Actual Finish` parses short |
| 39 | hiding a control where an option cannot work leaves every state a way out | `p2_hidden_vs_refused.py` A, B (law1); `p06_stuck.py` (arch) | **FELL** — a switch ON and hidden, twice, by ordinary accepted steps |
| 40 | a page with scripting off has four views | `p01_views_noscript.py` (arch) | **FELL** — one |
| 41 | "set" and "clear" are told apart by the page | `p04_required_noop.py` (arch) | **FELL** — the same bytes |
| 42 | an auto-submitting select is a harmless enhancement | `p02_auto_select.py`, `p02c_dropped.py` (arch) | **FELL** — a step per arrow key; a choice made 300 ms into a call is dropped without a word |
| 43 | a walk over FORMS proves "every control" | `p05_controls.py`, `p05b` (arch) | **FELL** — four visible controls are no form; the tables cannot be opened; one rule shows them |
| 44 | the first .mpp an analyst drops is met by the page | `p17_tour.py` (arch); the picture looked at by the reviser | **FELL** — the tour opens over it, pointing at a title box that is not there |
| 45 | the whole-mapping form is the only safe shape | `p20_stale_form.py` (arch); the reviser's `rev_patch_plugin.py` | **FELL** — a stale form removes a field it never showed. "Absent keeps": 427 of 427 existing tests green |
| 46 | a card under its slot takes a dropped file | `p24_drop_on_card.py` (arch) | **FELL** — refused: the card is outside the drop zone |
| 47 | a test the first C2 brief said "MUST HOLD" survives that brief's own A1 | `plug/skc_a1_plugin.py` (arch); run again | **FELL** — "1 failed": it moves by name |
| 48 | `ls-card` is a class of its own | grep on Cmaps (arch) and on main (the reviser) | **FELL** — taken; `ls-chip` too |
| 49 | "one short line" costs an Excel-only analyst nothing | `p09_excel_lines.py` (arch) | **FELL** — three notices, +186 to +216 px. One line a page |
| 50 | a half-mapped pair is an honest comparison | the reviser's `r2_half_mapped.py`; two gates tried in memory (`plug/rev_gate_plugin.py`, `rev_gate2_plugin.py`) | **FELL** — "4 removed", in three exports. A gate that answers `None`: "2 failed, 443 passed" (B4 pins an unmapped pair's WORKBOOK); one that compares with the other side's items withheld: "445 passed", the workbook written with no compared row |
| 51 | "everything lives in a document" is free | `p26_relayout.py` (arch) | HELD with a PRICE — a switch that paints nothing costs a layout (0.5 s at 204 rows; ~10 s at ~4,000): stage E |
| 52 | the names stage C introduces are free | the reviser's grep on main | HELD — `ls-plain`, `ls-sched`, `ls-field-chip`, `lsFields…`, `lsSlack`, `data-ls-auto`, `data-ls-keep`, `data-ls-option`, `data-ls-stands-for`, `data-ls-focus-next`: 0 hits. C0 runs it again |
| 53 | a new line of the page needs no edit of B11's census file | `tests/lodestar/test_lodestar_schedule_words.py` read on main (`_STEM`, `TABLE`, `test_every_function_that_carries_a_sheet_word_is_typed`) | **FELL** — the census reads the SOURCE: a literal with "row", "column", "sheet", "skipped" or "usable" needs a table entry. The proposed lines were reworded without them (C-COMMON rule 9) |
| 54 | (the reviser's own) refusing a GET from another origin breaks none of the page's own requests | C1a's rule put into `_gate` in memory (`plug/rev_getgate_plugin.py`): the server, API and restore files, then the two browser files | HELD — "215 passed" and "104 passed"; of 1,855 GETs seen, 0 refused (the page's own are same-origin, a test client's carry no fetch metadata). NOT run: a page from the internet |
| 55 | (the reviser's own) a switch can be turned OFF in a mixed pair without a change under the action | `r4_switch_mixed.py`: `lodestar_schedule.switch` on an Excel list beside a schedule that holds the state | HELD — it sets the state only where a document holds it, as the clear does; today's refusal is the ACTION's (`_pair_refusal`): L8 is C2b's alone |

No sub-stage builds on a row marked UNVERIFIED without refusing by name (7, 27-31), flagging it for the test build (23, 33) or carrying a
seam (22).

## 4. D5, rulings 15 and 16, "Stage C owes" — every sentence, and who builds it

| the contract's sentence | built by |
|---|---|
| D5: a list slot takes .xlsx, .mpp and .xml, by the bytes; 64 MB | BUILT (B8, B11's `accept`); C5b gives the page its sentence on the 64 MB (G31: no page text states it today — SKC3-16 j) |
| D5: the card — swimlane field (Text1–Text30, alias first), include flag (Flag1–Flag20) | C5a (the offer is the reader's `text_fields` / `flag_fields`) |
| D5: "add a field" (standard fields the file carries, then custom) with removable chips; at most six (G7) | C5b; the four table fields refused in C2a |
| D5: one line of counts (flagged, drawn, left out by name) | C5a from C2a's facts — "selected", not "drawn" (L17); the names: C5b |
| D5: one mapping PER slot; a second schedule starts from the other slot's where the same fields exist | BUILT (B9); C2b item 1 adds the replaced document's |
| D5: the DRIVING SLACK section — target, "show driving slack", "show the change from PRIOR" | C6 |
| D5: "a typed Unique ID with a list … to pick from; it need not be on the slide, though its name then never leaves" | C6, under 2.1 (2): typed ID + the SELECTED rows; the name read back on the page only (C2a's fact) |
| D5 / ruling 15: with an Excel list on either slot the controls are HIDDEN and ONE plain line stands in their place | C5a (slot, page), C6 (pair), C9 (basis); C10 the census |
| D5: save the clearing of a target a schedule document still holds | C6 — and the turning OFF of a switch it still holds (2.2) |
| D5: matching falls back to today's rules | BUILT (unchanged) |
| D5: swap keeps the target and re-checks it | BUILT (B9); C6 shows the new CURRENT's reason |
| D5: the actions keep refusing by name as the backstop | BUILT (B9) + C2a (the four table fields) + C2b (the change across two day lengths, a target call with no target, a switch ON in a mixed pair) + C4 (the basis) |
| D5 / ruling 16: the delta basis, in the tables and every export | C3 (rule) → C4 (documents) → C7 (tables) ‖ C8 (record, exports, restore) → C9 (page). "Every export SHOWS it": O4 |
| D5: every control a working form without scripting | C1a (routes), C1c (what is no form is not shown; the tables are), C5a / C5b / C6 / C9 (forms), C0 + C10 (the proof, over every VISIBLE control) |
| D5: every action undoable and named in the session log | BUILT for the three actions (B9); C2b names the kind of field change (L16); C4 for the basis; C10 walks every control |
| ruling 15: "one short line says what loading a .mpp would add" | C5a / C6 / C9 — the proposals are C-M4 §1's; B11's census judges them |
| G51's words: "Unique ID 0 — the project summary task", never "(no name)", never the Title | C2a (the fact) + C5b (the renderer); `tests/reports/test_schedule_task0.py` HOLDS |
| "Stage C owes": the form routes, the script, all four views | C1a, C1b; every page sub-stage (four views with scripting on; one with it off) |
| "Stage C owes": the target picker waits on the lead's Law-1 ruling | 2.1 — amended; L1 |
| B9's open items 1-5 | C2b (1, 2 as ruled by L8, 4), C2a (3), C0 + C6 (5) |
| ruling 17: the driving slack's edge cases "checked by test and listed for the operator" | NOT stage C's, and owned by nobody until now (SKC3-15): stage E writes the tests, stage F the list (section 6) |

## 5. The open questions

### For the LEAD (a design choice, one place each; the default is what the briefs build)
- **L1** R-L1 as amended in 2.1 — confirm, or name the limit to change. Default: as written.
- **L2** Ruling 16's figure is SHOWN only where the task's own calendar and the project calendar count the same; 481 of the corpus's
  9,259 rows are refused by name until O2 is answered — or every row is shown on the task's own calendar (the converter's rule), and
  the ADR says C-COMMON's rule 7 is set aside for them. Default: the first — one constant.
- **L3** Ruling 16's carrier: a number of its own (field, column, twelfth cell) — or one of the six extras (cheaper; but a TEXT cell, a
  slot taken, and D2 would draw it beside the item). Default: its own. Rule it after O4.
- **L4** B9 item 1: a replacing schedule starts from the replaced document's fields, then the other slot's. Default: build.
- **L5** The offer stays Text1–Text30 / Flag1–Flag20 (the operator's words) though 20 of the 27 real .mpp define no Flag field and 9 no
  Text field — or the include also offers MS Project's own Yes / No fields (the action already takes them). Default: the narrow offer,
  with its line. (`SCHEDULE_HELP` today promises "the Yes / No field": C5b makes the help say what the card offers.)
- **L6** Extras on Compare stay per slot, the card saying what the tables show — or "add a field" changes both slots in one step.
  Default: per slot.
- **L7** C1a stops setting `SO_REUSEADDR` on Windows. Default: build it; UNVERIFIED until the test build.
- **L8** Backstops B9 did not have: "show the change" refused, turned ON, where the two files count a day differently; a `target` call
  clears ONLY with `action=clear` (absent or empty: refused — it clears today); a target no file holds stays set and the toast says why
  nothing shows; **a switch turned OFF is accepted wherever a document holds the state, a mixed pair included (B9's item 2 becomes
  "refuse ON only").** Default: build all four (B9's pins that move, by name, are in C2b's return).
- **L9** A pair with fields chosen on ONE schedule: **(a)** the comparison waits — no Compare slide, no PowerPoint, no PDF, a workbook
  with no compared row; the page and the refusals say which slot's fields to choose — or **(b)** the plan's first default: the
  comparison stays ("N removed") and the card offers one button. Default: **(a)** — (b) lets a false comparison leave in three exports (run today). The button "Use the PRIOR schedule's
  fields" is built either way (C5b).
- **L10** The left-out words' renderer is C5b's: one owner. Default: C5b writes, B11's census judges.
- **L11** Caps: 100 left-out tasks named per card (the rest counted by reason); 300 selected rows in the target's list. Default: those.
- **L12** The card's and the section's markup stay in `web/lodestar_studio.py` (2,100 lines on main; about +500) — or a new page module
  (four registrations). Default: stay.
- **L13** (SKC3-14) `mapping` keeps a field a body does not name, with `add=` / `remove=` for one extra — or the plan's first design:
  the body is the WHOLE mapping, every form carrying it through one helper, a stale form named in the README. Default: the first
  (measured: no existing pin moves; it has had no skeptic). Going back costs C2b's A8, C5a's and C5b's forms and one test of C4.
- **L14** (SKC2-04) An EXTRA on Compare is paired on its key AND its label — where two files give one field id two aliases the prior's
  cell is empty and PRIOR's card says why — or stays paired by key alone (B6, G34's text), named in the README. Default: C7 builds the
  first; `::test_each_selected_field_is_a_prior_and_current_pair_matched_by_key` holds (its fields share a label).
- **L15** (SKC3-05) A press that changes nothing answers with the page and no word, as the title and window forms do — or the banner
  says "Nothing changed". Default: no word; C10 asserts the session is identical.
- **L16** (SKC3-16 c) The log names the KIND of a single field change — "CURRENT: swimlane field chosen", "… a field added", "… a field
  removed", "… Finish measured from a date" — never a label (Law 1); a body that changes several fields keeps "… schedule fields
  changed". Default: build (the pins in `test_lodestar_bounds.py` send several fields and hold).
- **L17** (SKC3-11) D5's "drawn" is "selected" in the card's counts and in the action's sentence — one word for one number (the slide
  may still leave rows OFF). Default: "selected".
- **L18** (SKC3-09) The tour gains no eighth step for the card. Default: none (`len(TOUR) == 7` and five "OF 7" pins hold).
- **L19** (SKC1-04) A GET from another origin that is not a top-level navigation is refused — or it is a NAMED limit in the README.
  Default: C1a builds it.
- **L20** (SKC3-16 f) The same file on the Timeline and in a Compare slot is mapped twice. Default: not built (section 6).

### For the OPERATOR (plain words; only what is theirs). O3 and O5 BEFORE group 2; O2 whenever; O1, O4, O6 before stage D2 / F.
- **O1 — who else uses this computer, and do you accept what that means?** "LODESTAR 2.5.0 has no lock on its pages. While it is open,
  another PROGRAM on the same computer — or another PERSON signed in to it, or connected by remote desktop — can read what LODESTAR
  shows, read any field of a .mpp you loaded, load a file of its own, change the slide, and stop it. Nothing on a NETWORK can reach it.
  Is this computer ever used by a second signed-in person or by remote desktop while LODESTAR is open?" (a) No, it is mine alone.
  (b1) Yes, sometimes — ship 2.5.0, I accept that until the lock exists. (b2) Yes — then no .mpp on a shared computer until the lock
  exists: say so in the README. (c) I am not sure. *We recommend answering as it is. A lock is the next unit after 2.5.0 either way; it
  stops another person, not another program of your own.* One more thing you should know: to pick a driving-slack target that is NOT on
  the slide you will TYPE its Unique ID as MS Project shows it — LODESTAR will not list the schedule's tasks (a list of every task name
  would sit on the page for any of the above to read).
- **O2 — a fifteen-minute check in MS Project** (it decides whether "Finish minus Baseline Finish" here is the SAME number as MS Project's
  Finish Variance. Until you check, LODESTAR shows the figure only where the two ways of counting agree — 95 of every 100 tasks in our
  test files — and a dash, with the reason, for the rest). "Open `Hard_File_updated3.mpp` and `Large Test File2.mpp` in MS Project (do
  not save). Show the columns Unique ID, Baseline Finish, Finish and Finish Variance. Tell us EXACTLY what Finish Variance prints, unit
  and all, for:
  1. Hard_File_updated3, Unique ID 256 — a plain task. We expect 20.75 days.
  2. Large Test File2, Unique ID 6459 — a task on a calendar of its own. 400.21 days if MS Project counts on the task's calendar, 399.21
     if on the project's.
  3. Hard_File_updated3, Unique ID 94 — its own calendar AND a resource with a calendar. 32.94 or 14 days.
  4. Hard_File_updated3, Unique ID 14 — a figure that falls exactly between two hundredths. 119.63 or 119.62 (27.63 or 27.62).
  5. Hard_File_updated3, Unique ID 146 — a task whose duration is in ELAPSED days. 26.5 days, or 37.21 edays.
  6. A task with NO baseline: insert a new task (do not save) — what does its Finish Variance say?
  7. In Large Test File2: Project → Change Working Time → the calendar "Dynetics Standard" → Exceptions → "Thanksgiving" → Details: its
     start, how it ends ("End after … occurrences" or "End by …"), and whether 11/28/2019 is a nonworking day."
  (a) I will check before 2.5.0 ships. (b) Ship it as built — figures where the two counts agree, dashes elsewhere — and say in the
  README it was not checked against MS Project. (c) Hold this one feature for a later version. *We recommend (a).* What each answer
  does: 1 other than 20.75 → the feature is held until we understand why (c). 2 → which calendar: the 465 tasks on a calendar of their
  own are then shown by that rule; a figure that is neither → they stay dashes. 3 = 14 while 2 = 400.21 → a resource's calendar enters:
  tasks with their own calendar and a resource stay dashes. 4 → how a tie is rounded. 5 → elapsed tasks. 6 → O5. 7 → eleven tasks.
- **O3 — on the Compare page, what should the new figure show?** (a) One column for last month's file and one for this month's.
  (b) Those two and the change between them. (c) This month's only. *We recommend (a).*
- **O4 — should the new figure also be DRAWN on the slide?** (a) No: you see it in the on-screen table and in the Excel export; **you will
  NOT see it on the PowerPoint or the PDF — it is stored inside them, so a restore brings it back.** (b) Yes, beside each item, as driving
  slack is — the PowerPoint and the PDF then show it too. *Your ruling said "in the tables and every export": if you meant to SEE it in
  the PowerPoint, choose (b); the painting is a later stage's work either way. With no answer we build (a).*
- **O5 — a task with no baseline date:** (a) show a dash. (b) show 0, if that is what MS Project shows (O2's line 6 will tell). *We
  recommend (a): LODESTAR never makes up a figure.*
- **O6 — which browser opens LODESTAR on the laptop you use for real schedules?** (a) Microsoft Edge, set up by my organisation.
  (b) Microsoft Edge, my own settings. (c) Chrome or another. *We ask because Edge has features of its own that send a page's text to
  Microsoft — "Find on page" does it unless switched off. LODESTAR's page asks the browser not to translate or suggest; the README will
  say what to turn off, or to use an InPrivate window. Your answer tells us what to test on your test build.*

## 6. What stage C leaves

- **To D2:** the slack run and the legend entry (the switches change the documents and the record in C; nothing is painted until D2);
  ruling 16's run only if O4 is answered (b).
- **Not built, on purpose:** a per-slot clear on Compare; a search of tasks by name; a change column for ruling 16; a count of how many
  tasks carry each offered field; an eighth tour step, new Show-me demos and palette commands for the card (SKC3-09: not touched); the
  other PAGE's fields offered to the same file (L20); a view switch with scripting off (it is not shown there: `ls-js-only`).
- **To E:** the ~10 s layout under the session lock at ~4,000 drawn rows — paid even by a switch, an extra or a basis that paints
  nothing, because the layout cache is keyed by the whole documents (`cached_layout`; 0.50-0.68 s at 204 rows against 0.08 s for a
  cached view: SKC3-16 i — the key is built in `web/onepager.py` / `web/onepager_compare.py`, files stage C gives to nobody); headed
  browsers, Edge, Firefox, Safari before 15.4; MS Project's own XML; **ruling 17's edge cases as tests** (finished tasks, constraints,
  lags, different calendars, summary links).
- **To F (the README, the USER-GUIDE, the ADR):** `lodestar/README.md`'s false sentence and the exposure in plain words (2.1 (4)); what
  to turn off in Edge; ruling 16's sentence — counted between the times the two dates hold, in days of the file's declared day, shown
  only where the task's own calendar and the project's count the same, agreeing with the converter's figure on every one of the 9,259
  tracked values in the converter's own unit (for Baseline Finish alone), rounded half-up by LODESTAR's own rule, NOT yet checked
  against MS Project (or O2's result); the refusal kinds; R-L1 as ruled; **ruling 17's list for the operator**; what fell (section 3);
  every UNVERIFIED below.
- **To the lead, beyond stage C (found by the attack):** (i) the converter writes four recurring exceptions with one date more than
  their `Occurrences` (Thanksgiving, "Dynetics Standard"): that day is a day off in the driving slack's ruler and in the PRODUCT's CPM
  too (`reports/schedule_read.py` and `importers/mspdi.py` take the same dated entries) — never checked against MS Project (SKC2-10);
  (ii) G35's duration extras divide by the calendar's day where a file declares none, the converter by 480 (SKC2-06); (iii) B6's extras
  put PRIOR's value under CURRENT's label where two files alias one field differently (L14).
- **To the operator's test build:** start LODESTAR twice (L7); `localhost` against `::1`; O2's check; in the operator's own browser,
  Ctrl+F and the translate bar on the studio page (O6); a real .mpp with no Flag field (L5's line read by its reader).

## 7. UNVERIFIED (carried unless a sub-stage settles it)

- MS Project's own Finish Variance: its calendar, a resource's calendar, an elapsed task, its cell with no baseline, its rounding at a
  tie, the unit of its own XML element, a manually scheduled task (4 in the corpus, none with a stored variance) — O2.
- Every calendar form the corpus lacks inside a counted span (row 7): refused by name, never counted.
- Microsoft Edge on a loopback page: Find on page's related matches, Translate, text prediction, `writingsuggestions`; a page from the
  INTERNET against C1a's GET rule (the browser's own local-network rules); `localhost` → `::1`.
- Windows and macOS: the bind (row 23), every browser but headless Chromium (a closed select on an arrow key; `SubmitEvent.submitter`).
- L13 against B11's words file and the browser files; that the fifteen briefs each fit one agent; the token cost of a picture.
- B11fix's and B7bfix's final words and function names (in flight); #753's effect on the archive's member count.
- The script's last-value rule and the pin experiment (C-M1), the GET surface and the browser cache (C-M2), the converter's bytecode
  (C-M3), the sizes at 2,126 / 20,000 / 200,000 tasks (C-M4): each executed by its mapper, none run again since.
- The 248 images of the intake were not searched for a screenshot of an MS Project table (the law2 skeptic's own UNVERIFIED).
