# DESIGN-DD — the data date starts at the schedule's status date (R-84 (3))

Mapper and designer: DD-MAP, 2026-12-10. Tree: `wt/OP` at `c664873d` (read-only; nothing tracked edited).
Probes: `dd/probes/DD-MAP/` — `probe_dd.py` (live LODESTAR archive) -> `probe-pristine.txt`, `out-pristine/`;
`premises.py` -> `premises.txt`; `StatusProbe.java` (MPXJ oracle) -> `mpxj-status.txt`; `twin.xml` (the
committed `.mpp` converted by the repo's own `MpxjToMspdi`).

The operator, verbatim (R-84 (3)): "3 yes - and if comparing files I want you to use the most recent version".
A NUMBERS line (LAW 2): the data-date line, its legend entry and the subtitle's date are read as facts.

---------------------------------------------------------------------------------------------------
## 0. What the pristine head does — MEASURED

`probe-pristine.txt` (archive `wt/OP/lodestar/LODESTAR.pyz`, the operator's own `.mpp`, Text4 / Flag13, no date typed):

| what | value |
|---|---|
| `/api/state` `dataDate` / `dataDateChosen` | `2026-12-10` / `false` |
| takeaway sub | "the data date is 2026-12-10 (the computer's date)" |
| layout `today_x` | `None` (2026-12-10 lies more than 183 days past the data: `plot_window`, reports/onepager.py:3455) |
| page note | "Data date (12/10/26) lies outside the plotted window and is not drawn." |
| PPTX subtitle | "Prepared 2026-12-10 · 18 items · …" (no "data date": `made == today`, reports/onepager.py:4792-4793) |
| PPTX shapes | **NO 'Data date' line**, yet **'Legend text: Data date (12/10/26)'** is on the slide (see §7 F-1) |
| record `today` | `null` |
| typed 2025-02-07 | `dataDate 2025-02-07`, chosen, sub "(set with the Data date control)", subtitle "Prepared 2026-12-10 · data date 2025-02-07 · …", 'Data date' + 'Data date label' shapes, record `today "2025-02-07"` |
| restore of the typed deck | `dataDate 2025-02-07`, chosen `true` |
| Compare (golden LTF 2025-02-07 PRIOR, LTF2 2025-03-10 CURRENT), nothing typed | `dataDate 2026-12-10`, "(the computer's date)" |

The oracle for the date itself (independent of the reader under test):
- MPXJ `ProjectProperties.getStatusDate()` on the `.mpp` (`StatusProbe.java`): **2025-02-07T17:00** on BOTH the committed
  twin (`00_REFERENCE_INTAKE/mpp/Large_Test_File.mpp`, sha256 96ceb7d1…) and the operator's file (b196f7b4…);
  `DefaultEndTime=17:00` (the stamp is the project's default end of day). `getCurrentDate()` returns the READ time.
- A std-lib `iterparse` of `<StatusDate>` (`premises.py` PP1) == `schedule_read.read_mspdi(...).status_date` on five
  files: twin.xml 2025-02-07T17:00, ssi_uid152 LTF 2025-02-07T17:00, fuse_ltf LTF2 2025-03-10T17:00, Hard_File_updated
  2026-08-11T17:00, Hard_File_updated4_24h 2026-11-12T17:00. **HOLDS 5 / 5.**

---------------------------------------------------------------------------------------------------
## 1. MAP — every place the data date is decided, defaulted, labelled, stored, drawn

### 1a. DECIDED (the value)
- LODESTAR: `LodestarHandler._dates` (src/schedule_forensics/lodestar/server.py:631-637) — `st.onepager_today or
  clock`, clock = `self.server.today or dt.date.today()` (:636: the ONLY clock call in every LODESTAR-served module —
  grep of `date.today()` over lodestar/, web/lodestar_*, web/onepager*, reports/session_payload, reports/onepager*,
  pptx, pdf). Page-AGNOSTIC today. Called by `_studio` (:821-823), `_preview` (:856-858), `_get` (:918-920, once,
  before the route is known: the launch, both studio pages, `/api/state`, all six exports).
- POLARIS²: `_onepager_dates` (web/app.py:1492-1497), same rule, its own clock. Used at app.py:4321-4484.
- The session value: `SessionState.onepager_today` (web/state.py:775-778), `LodestarState.onepager_today`
  (lodestar/server.py:331), the protocol `OnePagerSession.onepager_today` (web/onepager_common.py:151-154) and the
  snapshot (:197). `None` = "the computer's date". ONE setting for both pages (ADR-0541).
- SET / CLEARED: `set_today` (web/onepager_actions.py:368-391) — shared with POLARIS². "clear" -> `None` with
  "Data date cleared — the red line is drawn at the computer's date." LODESTAR wraps it in `perform` action
  "today" (web/lodestar_actions.py:291-303; refuses when `onepager_today is None` after an apply).
- PREVIEW: `_preview` sets `copy.onepager_today` to a proposed ISO date (server.py:871-876).
- RESTORE: `restore_payload` (reports/session_payload.py:1163; :1224-1226) sets `onepager_today` from the record's
  `today` and says "data date X" or "the computer's date" … "applied to both pages".
- UNDO: `lodestar_history.CONTENT` (web/lodestar_history.py:37-50) holds `onepager_today` and the documents.

### 1b. WHERE THE STATUS DATE IS TODAY
- Read: `Schedule.status_date: dt.datetime | None` (reports/schedule_read.py:247), from `<StatusDate>` via
  `_parse_datetime` (:441-444: `_parse_iso`, offset dropped, wall clock; year < 1985 = absent) at :1461/:1509; an
  unreadable form -> `None` plus the note "The file's status date is not written as a date this program reads; no
  status date is shown." (:1392).
- Held: `OnePagerDoc.schedule` (reports/onepager.py:621, compare=False, repr=False) — the live document only.
  `web/lodestar_schedule.document` (:180-245) builds the document; **no field carries the status date**; after a
  restore `schedule is None` (PP2). `OnePagerDoc` has no status field (`status_column` is an Excel list's column
  letter).
- Nothing in LODESTAR reads `schedule.status_date` (grep: only `web/state.py:1391`, POLARIS²'s project grouping).

### 1c. LABELLED (words)
- `today_words` (web/onepager.py:525-529): "(set with the Data date control)" / "(the computer's date)". Read by
  BOTH `slide_sentences` — Timeline web/onepager.py:754 (:792), Compare web/onepager_compare.py:843 (:895) — which
  the studio imports (`timeline_sentences` / `compare_sentences`, web/lodestar_studio.py:116, :145) and POLARIS²'s
  bodies call (onepager.py:832-834, onepager_compare.py body). PP3: every caller passes `chosen` positionally.
- `chosen = st.onepager_today is not None` at: lodestar_studio.py:387 (`timeline_model`), :484 (`compare_model`),
  :1548 (`main_region` -> `_scrubber`), :2797 (`studio_state` "dataDateChosen"); server.py:924 (launch);
  onepager.py:805, onepager_compare.py:911 (POLARIS² bodies).
- `_scrubber` (lodestar_studio.py:843-880): the "Computer's date" ghost button (`action=clear`) when chosen.
- `today_form` (onepager.py:507-522; POLARIS² only, also imported by onepager_compare.py:80): "Use the computer's
  date" button when chosen.
- Help card (lodestar_studio.py:2654-2658): "Leave it blank for the computer's date."
- Studio JS (web/static/lodestar_studio.js): palette "Use the computer's date" (:800, runs `act("today",{action:
  "clear"})`); tour line "The data date is the computer's date until you set one." (:996).
- Launch tile (web/lodestar_launch.py:119-130): "`<date>` · set by you" / "· computer date".
- POLARIS² Compare read-me (onepager_compare.py:1025): "(the computer's date unless you set one)" — POLARIS² only.

### 1d. STORED (the record)
- `build_payload(st, page, program, today=st.onepager_today)` (session_payload.py:323-372; called with
  `st.onepager_today` at onepager_actions.py:889 and :1315): `"today"` = the CHOSEN date or `null`.
- Per list (`_list_record`, :224-245): source, sheet, layout, rows; a derived list adds derived, lane, include,
  extras, values, left_out (and `slack` on Compare). **No status date.**
- Excel door: settings sheet row `today` (:840) and per slot `{slot} derived/lane/include/extra n/left out n/slack …`
  (`_schedule_settings` :901); read back by `payload_from_sheets` (:955) / `_schedule_from_sheets` (:1037).
- Reader: `check_format` (:186-222) checks format / derivation only; unknown keys are ignored (not strict).
- `schedule_from_record` (:477-534) rebuilds the document; POLARIS² never reaches it (it has no restore route:
  app.py has no `restore_export` call; `read_list` refuses a format-4 workbook dropped as a list,
  onepager_actions.py:231-243; `schedule_sentences=None` refuses at session_payload.py:495-498).
- **PP2 (executed)**: a document from the committed twin, nothing typed, record built as the exports build it ->
  record `today None`, list keys `[derived, extras, include, lane, layout, left_out, rows, sheet, source, values]`,
  restored `onepager_today None`, message "… The computer's date and marking CUI applied to both pages." So **today's
  record cannot reproduce a status-derived date**: a record change is unavoidable (LAW 2).
- Rebuild-from-shapes (`_payload_from_deck`, onepager_actions.py:765; pptx_read): reads no date at all (a typed
  date is lost there today too) — a named limit, unchanged.

### 1e. DRAWN
- Window: `plot_window` (reports/onepager.py:3455-3477): no window -> axis widened to the data date when within 183
  days of the data, else not drawn + the note; with a window: drawn only inside it.
- Line / label / legend: Timeline layout (reports/onepager.py:4488-4507 `today_x`, `tl_anchor`; legend entry
  `("today", f"Data date ({mdy(today)})", -1)` at :4217, UNCONDITIONAL); Compare twin (reports/onepager_compare.py:
  2347-2364, legend :1933).
- Subtitle: reports/onepager.py:4775-4800 (Compare :2757): "Prepared {made} · " + "data date {today} · " when
  `made != today`.
- Painters: PPTX `vline … name="Data date"` + "Data date label" (reports/pptx.py:1532-1541); PDF twin
  (reports/pdf.py:1003-1009); studio `lodestar_slide.js` `dataDate` (:199, :399, :495); POLARIS² `onepager.js:144`,
  `onepager_compare.js:199` (`SFGantt.dataDateLine`).
- Source line: `timeline_source` / `compare_source` (onepager_common.py:85-117) carry `generated {made}` — not the
  data date. Provenance chip "DATA DATE {today}" (onepager.py:798, onepager_compare.py:899-902).

### 1f. COMPARE
- Two documents `onepager_prior` / `onepager_current` — "the operator's choice of slot, never inferred"
  (web/state.py:782-785). `swap_compare` (onepager_actions.py:456-466) exchanges them; message "Prior and current
  swapped."; LODESTAR logs "Prior and current swapped" (lodestar_actions.py:313-315).

### 1g. POLARIS² — which of these it runs, with what inputs
Shared modules it RUNS: `web/onepager.py`, `web/onepager_compare.py`, `web/onepager_common.py`,
`web/onepager_actions.py`, `web/state.py`, `reports/session_payload.py` (build_payload / payload_tables for its
Excel exports), `reports/onepager.py` + `onepager_compare.py` (layouts), pptx/pdf painters. Its INPUTS are Excel
lists only: `read_list` -> `parse_numbered_workbook` (onepager_actions.py:196-249); a derived document is built
only at `web/lodestar_schedule.py:236` and `reports/session_payload.py:529` (grep: the only `derived=DERIVED`
sites); POLARIS² imports neither `lodestar_schedule` nor any restore route. Its date comes from its own
`_onepager_dates` (app.py:1492). **So a document's status date can never be set inside POLARIS².**

---------------------------------------------------------------------------------------------------
## 2. DESIGN — the smallest change that is TRUE

### 2a. The rule
- A page's data date = the date the analyst SET (one, for both pages, as today), else the status date of the
  page's document — Timeline: `st.onepager`; Compare: **`st.onepager_current`** (the CURRENT role; Swap moves it) —
  else the computer's date. An Excel list carries no status date, so a list's page is exactly today's.
- The DATE of the stamp: `status_date.date()` — the wall-clock calendar date part, whatever the time (17:00 here;
  `_parse_iso` has already dropped any offset). That is the date MS Project displays ("2/7/25" on the operator's
  toolbar, PROBE step 1) and the conversion every POLARIS² page already uses (37 `status_date.date()` sites, e.g.
  web/components.py:90, web/driving.py:153). NEVER `+1 day`.
- What 17:00 means: MS Project stamps the status date with the project's default end time (MPXJ `DefaultEndTime
  17:00`): "progress reported through the END of Fri 2025-02-07". MS Project draws its red line at the END of that
  day (screenshot x=1610: 17:00 -> 1608.8, midnight -> 1609.8). LODESTAR puts every date at the START of its day: a
  bar runs x(start date)..x(finish date), the shading ends at x(Stop date). So the slide draws the line at the
  LEFT edge of Fri 2/7 — **one day = 2.10 pt to the left of MS Project's, on the operator's 13-month axis**
  (0.22 % of the slide's width). It is NOT one day off to the eye in any way that changes a reading: (i) the
  label and subtitle say 2/7/25 = 2025-02-07, the file's own date; (ii) every bar end is drawn by the same
  start-of-day convention, so the line keeps its place relative to the bars; (iii) the shading ends at x(Stop date)
  = x(2025-02-07) = the line, exactly as MS Project's progress line ends at its red line (CHECK.md: Done-part end
  7,319,305 EMU = data-date line 7,319,305 EMU). Moving the line to x(2/8) would print "2/7/25" one day right of
  where the shading ends — rejected. This geometry is the operator-probe's run-2 deck (typed 2025-02-07), already
  checked by two Fable agents; the change only makes it the default.

### 2b. Where it is decided — ONE function
New in `web/onepager_common.py` (shared module; only LODESTAR calls it):
```
DATA_DATE_CHOSEN, DATA_DATE_STATUS, DATA_DATE_CLOCK = "chosen", "status", "clock"
def page_status_date(st, page) -> dt.date | None        # compare: st.onepager_current; else st.onepager
def data_date(st, page, clock) -> dt.date               # chosen, else page_status_date, else clock
def data_date_basis(st, page, today) -> str             # chosen if st.onepager_today is not None;
                                                         # status if page_status_date(st, page) == today; else clock
```
`data_date_basis` is TRUTHFUL whatever date a caller passes: it says "status date" only when the drawn date IS the
status date (a test that hands an arbitrary `today` gets "the computer's date", today's words).
`page` accepts "compare" / "timeline" / "onepager" (anything not "compare" is the Timeline, as `page_of` does).

### 2c. The document carries its status date
- `OnePagerDoc.status_date: dt.date | None = None` — the LAST field (after `schedule_digest`), compared, shown in
  `repr` only when set (`_repr_since_2_4`, reports/onepager.py:484-495: an Excel list's repr does not move).
- `web/lodestar_schedule.document` (:180): `status_date=schedule.status_date.date() if schedule.status_date else
  None`. `remap` / `_with_state` / `adopt` / `switch` / `retarget` go through `document()` or `replace()` and keep it.

### 2d. The record (format 4 — never released — stays 4)
- `_list_record` (session_payload.py:224): a DERIVED list with a status date writes `"status_date": "YYYY-MM-DD"`;
  a list with none writes NO key (a schedule without a status date — every synthetic fixture — moves no byte; the
  L4 precedent of R-83). An Excel list's record never gets the key (B0's pins).
- `schedule_from_record` (:477): absent / `null` -> `None`; an ISO date -> that date; anything else -> PayloadError
  "the record's {slot} schedule carries a status date that is not a date" (refused by name, never repaired).
- Excel door: `_schedule_settings` (:901) adds `("{slot} status date", iso)` when present; `_schedule_from_sheets`
  (:1037) reads it back.
- The record's top-level `"today"` keeps its meaning — the CHOSEN date or `null` — so a restore of a deck exported
  on the status date restores NOT chosen, the list's status date, and so the SAME date and the same words; Swap
  after a restore still follows the roles; clearing a typed date after a restore returns to the file's date.
- What a restored deck shows without the `.mpp`: the status date its record's CURRENT (Compare) / list (Timeline)
  carries = the date its export drew. A deck from an older 2.5 development archive (no key) restores at the
  computer's date, as it does today. A deck that LOST its record (rebuild from shapes) restores at the computer's
  date — the existing limit for a typed date too (named, unchanged).
- A dev archive that predates this change (the operator's 12-05 build) reading a NEW record ignores the key and
  draws the computer's date (the reader is not strict on keys) — dev builds only; format 4 is unreleased.

### 2e. LODESTAR's server and studio
- `_dates(self, page)` (server.py:631): `(data_date(st, page, clock), clock)`. Every caller names its page:
  `_studio(page)`, `_preview(page)` (computed AFTER the example is put on the copy), and in `_get` per route —
  each studio page by its PAGES key, `/api/state` by its query, the Timeline exports (`onepager`) / Compare exports
  (`onepager-compare`), and `/launch` by the Timeline.
- Studio words: `timeline_model` (:384) / `compare_model` (:482) pass `status=…` (below) to `slide_sentences`;
  `today_words(today, chosen, status="")` and both `slide_sentences(..., *, status: str = "")` gain a KEYWORD-ONLY
  argument whose default is today's bytes — POLARIS²'s calls (positional, PP3) do not change.
- `studio_state` (:2726): keeps `dataDateChosen`; adds `"dataDateBasis"` ("chosen" | "status" | "clock") and
  `"dataDateDefault"` ("status" | "clock": what clearing returns to).
- `_scrubber` (:843) / `main_region` (:1546): the clear button's label follows `page_status_date(st, page)`.
- JS (`lodestar_studio.js`): the palette entry (:800) and the tour line (:996) read `S.dataDateDefault`.
- `set_today` clear message (onepager_actions.py:368), `swap_compare` message (:456), `restore_payload`'s sentence
  (session_payload.py:1224-1226): each adds its status-date words ONLY when a status date exists (POLARIS² never has
  one, so its bytes stay).
- Launch tile (lodestar_launch.py:130): a third word for the status basis.

### 2f. The cases
- File with NO status date (absent, unreadable, the 1984 sentinel): the computer's date, "(the computer's date)" —
  today's behaviour; the reader's existing note says an unreadable one was not read. (MS Project itself falls back
  to its Current Date when the status date is NA — UNVERIFIED here: no MS Project in this sandbox.)
- Two files with different status dates (Compare): the CURRENT's. PROPOSED (operator word W6): a studio notice when
  the CURRENT's status date is EARLIER than the PRIOR's — the one case where "the CURRENT role" and "the most recent
  version" disagree.
- Mixed Compare (CURRENT an Excel list, PRIOR a schedule): the computer's date (the CURRENT carries none).
- Status date outside the plotted window: `plot_window`'s existing rule — the axis widens to it within 183 days of
  the data, else the line is not drawn and the page says "Data date (…) lies outside the plotted window and is not
  drawn." (with a window: outside the window, same note). See §7 F-1 for the legend.
- A typed date stays when a new schedule is loaded (ONE setting, ADR-0541): the page says "(set with the Data date
  control)". Operator word W5.
- Status date == the computer's date: the subtitle omits "data date" (made == today, existing rule) — true.

### 2g. Nothing moves for an Excel list or for POLARIS²
By construction: a status date is set only by `lodestar_schedule.document` and `schedule_from_record`; every new
argument is keyword-only with today's default; `_onepager_dates` (app.py:1492) is not edited. Guards that prove it
(they must stay UNEDITED and green): tests/web/test_onepager_data_date.py, tests/web/test_onepager_source.py,
tests/web/test_onepager_page.py, tests/web/test_onepager_compare_page.py, tests/web/test_dd_line_ledger.py,
tests/reports/test_record_2_2.py; LODESTAR's Excel-list pins tests/lodestar/test_lodestar_data_date.py,
tests/lodestar/test_lodestar_launch.py (:168 "2026-09-01 · computer date"), tests/lodestar/test_lodestar_studio_api.py
(:225, :338). NEW guard (T8): an AST census — `OnePagerDoc(...)` / `replace(...)` with `status_date=` appears only
in web/lodestar_schedule.py and reports/session_payload.py, and web/app.py never imports `data_date` —
mutation: add `status_date=` to `parse_numbered_workbook`'s document -> red by name.

---------------------------------------------------------------------------------------------------
## 3. FILES TO CHANGE (path:line, function)

| file | where | change |
|---|---|---|
| src/schedule_forensics/reports/onepager.py | :576-630 `OnePagerDoc` | `status_date: dt.date \| None = None`, last |
| src/schedule_forensics/web/lodestar_schedule.py | :180-245 `document` | set it from `schedule.status_date.date()` |
| src/schedule_forensics/web/onepager_common.py | new, near :140 | `page_status_date`, `data_date`, `data_date_basis`, constants |
| src/schedule_forensics/lodestar/server.py | :631 `_dates`; :821 `_studio`; :856 `_preview`; :918-960 `_get`; :924 launch | page-aware date |
| src/schedule_forensics/web/onepager.py | :525 `today_words`; :754 `slide_sentences` | keyword-only `status=""` |
| src/schedule_forensics/web/onepager_compare.py | :843 `slide_sentences` (:895) | keyword-only `status=""` |
| src/schedule_forensics/web/lodestar_studio.py | :384 `timeline_model`; :482 `compare_model`; :843 `_scrubber`; :1546 `main_region`; :2654-2658 help; :2726 `studio_state` (:2797) | words, state keys, button label |
| src/schedule_forensics/web/static/lodestar_studio.js | :800 palette; :996 tour | read `S.dataDateDefault` |
| src/schedule_forensics/web/lodestar_launch.py | :119-130 `lodestar_launch_html` | third word (or a `basis` arg) |
| src/schedule_forensics/web/onepager_actions.py | :368 `set_today`; :456 `swap_compare` | words only when a status date exists |
| src/schedule_forensics/reports/session_payload.py | :224 `_list_record`; :477 `schedule_from_record`; :901 `_schedule_settings`; :1037 `_schedule_from_sheets`; :1224-1226 `restore_payload` | the key, its reader, the Excel door, the sentence |
| lodestar/LODESTAR.pyz | — | `python tools/lodestar/build_lodestar.py` |
| lodestar/README.md | :14, :95 | "your computer's date unless …" -> the status date |
| docs/STATE/lodestar-2.4-build/CONTRACT.md | new G entry | the rule, the record key, the named limits |
| docs/adr/NNNN | new | incl. premises tested / fell (QC-3) |
NOT changed: web/app.py, web/state.py, reports/onepager*.py layouts, pptx.py, pdf.py, every painter JS, schedule_read.py.

---------------------------------------------------------------------------------------------------
## 4. TESTS

### 4a. Pins of today's behaviour (grep: "computer's date", dataDateChosen, "Use the computer", onepager_today,
F3/Z digests, the record key census) — which MOVE, BY NAME (predicted; UNVERIFIED until the builder runs them red)
- MOVES: tests/reports/test_onepager_deck_exports.py::test_a_fitting_deck_exports_the_old_bytes[pptx|pdf|xlsx]
  (F3_DIGESTS, :351-381): its two `large-test-file-*` cases (fuse_ltf Large_Test_File, StatusDate 2025-02-07)
  export a record that gains `"status_date"` — the slide bytes do not move (the export is handed today=2025-06-01
  explicitly). The builder re-pins ONLY after proving (a) the Excel-list / synthetic cases' bytes are unchanged
  (split the digest by family, old value reproduced for them), (b) the decoded records differ by that one key.
- EDITED, does not fail: tests/reports/test_session_payload_schedule.py:866-871 (the LAW 1 key census `program`):
  gains "status_date" — its session has no status date, so the census cannot see the key; T6 adds a census run on a
  status-bearing record (else the guard is blind to the new key).
- MOVES: tests/lodestar/test_lodestar_pyz.py (archive byte-identical) — rebuild.
- STAY (synthetic schedules carry no StatusDate — grep: no `<StatusDate>` under tests/lodestar, none in
  tests/reports except test_schedule_read.py): tests/lodestar/test_lodestar_data_date.py, test_lodestar_launch.py,
  test_lodestar_progress_page.py (:750-941), test_lodestar_studio_api.py, test_lodestar_studio_browser.py,
  tests/reports/test_onepager_progress_layout.py (Z_DIGESTS, synthetic `_mspdi`), test_session_payload_schedule.py
  (round trips use synthetic schedules with `onepager_today=TODAY`).
- WATCH (real golden pair through the server, words grow by a few bytes): tests/lodestar/test_lodestar_schedule_page.py
  ::test_an_answer_for_the_largest_pair_stays_within_its_bound; test_lodestar_schedule_actions.py (SSI pair);
  test_lodestar_server.py `_needs_large` (no date pinned).
- POLARIS² guards (§2g) — UNEDITED.

### 4b. Red-first witnesses (each RED on the pristine tree)
- T1 reader->document: for 4 golden XMLs + twin.xml, `document(...).status_date` == the std-lib `<StatusDate>` date
  part (oracle independent of schedule_read); `None` for schedule_page.schedule(), the 1984 sentinel, "20260305".
  Red: AttributeError.
- T2 Timeline default (server, fixed clock 2026-09-01, golden LTF, nothing typed): `dataDate 2025-02-07`,
  `dataDateBasis status`, sub "(the file's status date)", layout `today_x` not None, PPTX 'Data date' line +
  subtitle "data date 2025-02-07". Red: dataDate 2026-09-01.
- T3 GEOMETRY ORACLE: on one server, the default deck's `ppt/slides/slide1.xml` == the deck with 2025-02-07 TYPED
  (byte equal); the two records differ only in `today` (null vs "2025-02-07"). Red: slide differs (no line).
- T4 Compare: PRIOR LTF (2025-02-07), CURRENT LTF2 (2025-03-10) -> 2025-03-10; Swap -> 2025-02-07 and the swap
  message says so; a typed date is untouched by Swap; mixed pair (CURRENT Excel) -> clock. Red: clock.
- T5 RECORD ROUND TRIP through PPTX, PDF and XLSX, Timeline and Compare: export (no date typed), new session,
  restore without the file -> the same `dataDate`, basis status, the restore sentence; Compare restore then Swap ->
  the PRIOR's. Red: restore draws the clock (PP2).
- T6 record shape: key written only when present; `null` and absent read as None; a non-date refused by name;
  Excel door round trip; LAW 1 census on a status-bearing record.
- T7 words: clear button "File's status date" on a status page and "Computer's date" on a list page; the clear
  message; `dataDateDefault`; launch tile; JS palette/tour under node + a browser check (chrome_kwargs).
- T8 POLARIS² census (AST) + mutation (above).
- T9 outside the window: a schedule whose status date is > 183 days from its data -> not drawn, the note names the
  status date.
- MUTANTS the verifier must see red BY NAME: data_date ignores status (T2); uses PRIOR (T4); record drops the key
  (T5); `+1 day` (T1, T3); words always "computer's date" (T7); `status_date` set on an Excel list (T8).

### 4c. Independent oracle
MPXJ `getStatusDate()` on the `.mpp` (`dd/probes/DD-MAP/StatusProbe.java`; CI has Java — a Java-gated test on the
committed twin, whose SKIP on CI is a finding, R-85's rule) and a std-lib reader of the XML (T1). Never
`schedule_read`.

### 4d. Size
SMALL-MEDIUM, two sub-stages + carry-in:
- DD-a (NUMBERS + record): §2c, §2d, T1, T5, T6, F3 re-pin by name. Builder Opus high; Fable verifier (record /
  restore = LAW 2; the record carries a file date = LAW 1 census).
- DD-b (seam + words): §2b, §2e, T2, T3, T4, T7, T8, T9, JS. Builder Opus high; Fable verifier (NUMBERS line).
- Carry-in (lead): archive rebuild, py3.10 job, README / CONTRACT / ADR, render-verify on the operator's file
  (PPTX via LibreOffice, PDF, studio) beside MS Project's screenshot.
Estimate: about one working day of builder time in all (UNVERIFIED estimate).

---------------------------------------------------------------------------------------------------
## 5. PREMISES (QC-3) — each with the probe that refutes it

| # | premise | probe | status |
|---|---|---|---|
| A1 | the reader's `status_date` = the file's | PP1: std-lib + MPXJ vs `read_mspdi`, 5 files | HOLDS 5/5 |
| A2 | today's record cannot carry a status-derived date (a record change is needed) | PP2 restore | HOLDS (restore -> clock) |
| A3 | POLARIS² can never hold a document with a status date | grep `derived=DERIVED` (2 sites), app.py has no restore route, `read_list` refuses format-4 workbooks | HOLDS by reading; EXECUTE (T8 + a POLARIS² upload of a format-4 xlsx) — UNVERIFIED as run |
| A4 | every LODESTAR date passes `LodestarHandler._dates` | grep: one clock call (server.py:636) | HOLDS by grep |
| A5 | `.date()` of the stamp is the date MS Project shows | operator toolbar "2/7/25" for 17:00 | HOLDS for 17:00; a 00:00 stamp UNVERIFIED |
| A6 | drawing at x(status date) reproduces the verified typed-date geometry | T3 (byte-equal slide XML) | to be RUN by the builder; CHECK.md already measured the typed deck |
| A7 | "most recent version" = the CURRENT role | the operator's word (R-84) | UNVERIFIED — operator; counter-case W6 |
| A8 | no status date -> the computer's date matches MS Project's fallback (Current Date) | needs MS Project | UNVERIFIED |
| A9 | a defaulted last `OnePagerDoc` field moves no Excel list byte / repr | `_repr_since_2_4` reading + the POLARIS² guards unedited | HOLDS by reading; EXECUTE in DD-a |
| A10 | format 4 needs no bump; unknown keys are ignored by older 2.5 dev readers | `check_format` :186-222 reading | HOLDS by reading |
| A11 | only the two LTF F3 cases move | grep for `<StatusDate>` in synthetic builders | HOLDS by grep; EXECUTE (split digest) |

---------------------------------------------------------------------------------------------------
## 6. WORDS FOR THE OPERATOR (each with my default)

- W1 the takeaway, Timeline: "the data date is 2025-02-07 (the file's status date)".
- W2 the takeaway, Compare: "On this slide the data date is 2025-03-10 (the CURRENT schedule's status date)."
- W3 the clear button / palette when a status date exists: "Use the file's status date" (scrubber: "File's status
  date"); on a list page unchanged "Use the computer's date". No second button (to get today, type it).
- W4 the clear message: "Data date cleared — the red line is drawn at the file's status date, 2025-02-07."
- W5 a typed date stays when a new schedule is loaded: DEFAULT keep (ADR-0541's one setting); alternative: loading
  a schedule clears a typed date.
- W6 reversed roles notice (studio only, never on the slide): "The CURRENT schedule's status date (2025-02-07) is
  earlier than the PRIOR's (2025-03-10). The data date follows the CURRENT schedule — Swap if the roles are
  reversed." DEFAULT on.
- W7 swap message: "Prior and current swapped. The data date is now the CURRENT schedule's status date, 2025-02-07."
  (only when no date is typed and it moved).
- W8 restore sentence: "… Data date: the file's status date, 2025-02-07. Marking CUI applied to both pages."
- W9 launch tile: "2025-02-07 · file status date".
- W10 help card: "Until you set one it is the schedule's status date — or, for a list or a schedule without one,
  the computer's date."; tour: "The data date is the file's status date until you set one."
- W11 the slide itself: NO new words (the subtitle already reads "data date 2025-02-07", as the operator's own deck).
- W12 the upload toast: NO change (the takeaway says it).

---------------------------------------------------------------------------------------------------
## 7. FINDINGS outside the design (for the lead)
- F-1 (pre-existing, LAW 2 TEXT, MEASURED `out-pristine/timeline.pptx`): when the data date is not drawn, the slide's
  legend still carries "Data date (12/10/26)" with no 'Data date' line shape — a key for a mark that is not there,
  on every exported slide of the operator's default today. Cause: the legend entry is unconditional
  (reports/onepager.py:4217; Compare :1933). DD removes it from the operator's default case (the line is drawn) but
  NOT from a status date outside the window. Fixing it moves the SHARED layout (POLARIS²'s slides too) — a ruling.
- F-2 (pre-existing, by ADR-0541's design): a deck exported on "the computer's date" restores on the RESTORE day's
  computer date, not the export's. Named; unchanged by DD.
