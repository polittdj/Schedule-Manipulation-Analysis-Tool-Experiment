# DESIGN-DD-v2: the data date starts at the schedule's status date (R-84 (3)), second pass

Designer: DD-V2, 2026-12-10. Tree `wt/OP` at `c664873d418f0b754f4183f63d76899e805402d9` (read only; `git status`
clean; nothing tracked edited). My own probe outputs are in `dd/probes/DD-V2/`. The attack (`dd/ATTACK-DD.md`) is
testimony. I re-ran or re-read the evidence behind each FELL I build on (§1b). This pass builds nothing.

The operator's words (R-84 (3)): "3 yes - and if comparing files I want you to use the most recent version".
This is a NUMBERS line under LAW 2. The data-date line, its label, its legend entry and the subtitle's "data date X" are
read as facts.

---------------------------------------------------------------------------------------------------
## 1. Premises: what held, what fell, and how the design changes

### 1a. Premise table (the printed lines are the attack's unless marked "DD-V2")

| # | premise | printed line | status |
|---|---|---|---|
| A1 | reader `Schedule.status_date` == the file's own `<StatusDate>` | `census.txt`: 67 of 72 committed schedules carry one; `raw==reader:True` on all 67; MPXJ `getStatusDate` == converted XML == reader on 29/29. DD-V2 re-read: `twin.xml:<StatusDate>2025-02-07T17:00:00`, `current_LTF2.xml:…2025-03-10T17:00:00`; `mpxj-status.txt`: `00_REFERENCE_INTAKE/mpp/Large_Test_File.mpp \| StatusDate=2025-02-07T17:00` (the operator's file: the same) | HOLDS |
| A2 | today's record cannot carry a status-derived date | `T3 timeline export: rec_today=None \| rec_status_date=ABSENT`; `R3 … schedule.status_date=None` | HOLDS: a record change is needed |
| A3 | POLARIS² never holds a document with a status date | `probe_polaris.py`: every case `slots derived={'onepager': None, …}`; "That workbook is a LODESTAR export, not a list …" | HOLDS (executed) |
| A4 | every LODESTAR data date passes through `LodestarHandler._dates` | grep: `lodestar/server.py:636` is the only clock in LODESTAR code. DD-V2 re-read: `_dates` :631-637, called by `_studio` :823, `_preview` :864 and `_get` :920 | HOLDS |
| A5 | `status_date.date()` is the date MS Project shows | 64 stamps at 17:00, 3 at 07:00 or 08:00, NO 00:00 stamp, no offset; the operator's toolbar shows "2/7/25" for 17:00 | HOLDS for 17:00 / 07:00 / 08:00. A 00:00 stamp is UNVERIFIED (no instance) |
| A6 | x(status date) reproduces the typed-date geometry | `members 19 vs 19; byte-equal 17; differ ['customXml/item1.xml', 'ppt/slides/slide1.xml']`; `slide1.xml equal after normalising the settings today: True` | HOLDS in substance. v1's T3 as written FELL (see F-c) |
| A7 | "most recent version" = the CURRENT role | none possible | UNDECIDED: the operator's word |
| A8 | a file with no status date -> the computer's date, matching MS Project's fallback | MPXJ writes `CurrentDate` = the conversion clock (`CurrentDate '2026-12-10T17:39:48'`), so the file's own Current Date cannot be read through the bridge | UNDECIDED (needs MS Project) |
| A9 | a defaulted last `OnePagerDoc` field moves no Excel-list byte or repr | `proto-off`: 30 / 94 / 15 passed; POLARIS² guards green; 33 non-status F3 cases byte-identical | HOLDS |
| A10 | format 4 needs no bump; older readers ignore the key | head: `Restored … The computer's date … applied to both pages \| onepager_today=None` | HOLDS for the head. v1's example of the 12-05 dev build FELL (F-d) |
| A11 | only the two large-test-file F3 cases move | 39 cases, moved only `large-test-file-Plng Pkg` and `-Honeycutt` (`['pptx','pdf']`; xlsx moves too once the Excel door is built) | HOLDS. The re-pin needs a provenance-keeping shape (§6) |
| A12 (new) | a TYPED date survives a deck that lost its record; under v1 a STATUS default would not | DD-V2 re-run on the head's src (`probes/DD-V2/norec-head.txt`): `tl-typed-norecord.pptx: … Data date 2025-02-07 … Rebuilt from the deck's shapes … \| onepager_today=2025-02-07` and `tl-default-norecord.pptx: … The computer's date … \| onepager_today=None`. Code: `web/onepager_actions.py:870` (`_payload_from_deck`) reads `settings.get("today")` | FELL: v1 §1d / §2d were false (F-a) |
| A13 (new) | ONE data date per session (ADR-0541) still holds | `C3 api compare: dataDate=2025-03-10` beside `C3 api timeline: dataDate=2025-02-07` (the attack's prototype) | FELL by construction: the operator's Compare rule makes the DEFAULT differ by page (F-b) |
| A14 (new) | the Title alt text may carry what the slide shows and nothing more (CONTRACT G27 :394-400, G38 :650-656; pinned by `tests/reports/test_deck_fallback_schedule.py:745` `set(deck.settings) <= _SETTINGS_KEYS \| {"derived"}`) | DD-V2 read | HOLDS. It bounds the fix for F-a (§2, the Title key) |

### 1b. What fell, and how the design changes

- **F-a (A12) v1's "rebuild-from-shapes reads no date" was false.** `_payload_from_deck` (onepager_actions.py:765-876)
  carries `"today": settings.get("today")` (:870) from the Title shape's alt text. `_record` (:879-907) writes that
  blob. Under v1 a deck that lost its record would draw the restore day's clock, although its subtitle reads
  "data date 2025-02-07". DD would have created that loss.
  **Change:** the Title settings gain ONE key, `"status"`, only when nothing is typed and the slide draws a schedule's
  status date. The key is `{slot: "YYYY-MM-DD"}` for the ONE slot whose date the slide draws: Timeline `list`, Compare
  `current`. The rebuild puts that date on that slot's rebuilt record. Nothing leaves in alt text that the slide does
  not already show, because the legend entry "Data date (2/7/25)" is unconditional (reports/onepager.py:4217) and the
  subtitle says "data date 2025-02-07" whenever made != today. This respects G27 / G38's alt-text limit (A14).
  Ruling L2.
- **F-b (A13) two default dates can be live at once.** The SETTING stays one value for both pages (ADR-0541). The
  DEFAULT is per page. Every sentence that spoke of "the data date" as one value is re-worded to say which page, or to
  give both: the launch tile, the restore sentence, the clear message. The words are in §4. Ruling L4.
- **F-c (A6) v1's T3 could never pass.** `slide1.xml` carries the Title alt text `LODESTAR slide: {…"today": …}`
  (reports/pptx.py:201 `SETTINGS_DESCR`, :1039-1041). The test is rewritten: the default deck and the typed deck agree
  on every member byte for byte, except the custom-XML record and the Title shape's `descr`. Those two are compared
  after decoding, and they must differ in exactly `today` (null vs "2025-02-07") and the new Title key `status`.
- **F-d (A10) v1 §2d's sentence about the 12-05 dev archive was false.** The attack measured `ab48e3ec`. It refuses
  both decks for G1's twelfth cell ("a values row … is wider than eleven cells") before it reads any DD key. I do not
  build on this; I delete the sentence. Neither the ADR nor the README says anything about how dev archives read a new
  record.
- **F-e v1 §4a's "test_session_payload_schedule.py STAYS" was false.** Two of its tests restore real status-bearing
  files (TP1, 2026-03-31; Hard_File_updated, 2026-08-11) through the EXCEL door, and so does
  `tests/lodestar/test_lodestar_restore_api.py::…[xlsx]`. They are not re-pinned. They are the red-first witnesses
  that the Excel half of the record is built (§6). The design's claim that "synthetic schedules carry no StatusDate"
  was too wide: `_MSPDI` in restore_api is a real file. That claim is withdrawn.
- **F-f (attack (e)) LAW 1:** the record carries a status date the slide may not show: the PRIOR's on Compare, and the
  file's own under a typed date. This is kept in the RECORD (custom XML, PDF attachment, Excel settings sheet) and kept
  OUT of the alt text (F-a). Ruling L1, with G49's precedent named.
- **Changed without an attack (DD-V2):** `OnePagerDoc.status_date` is `repr=False` (v1 had "repr when set"). G36's
  reason (reports/onepager.py:484-495, "a repr reaches assertion messages and logs") applies to a schedule-derived
  value. It also means no repr pin of a schedule document moves. Equality still compares the field.

---------------------------------------------------------------------------------------------------
## 2. THE RULE (precise enough to build from)

**Inputs.**
- `st.onepager_today: dt.date | None`: the analyst's typed date, ONE setting for both pages (unchanged).
- Each document's NEW field `OnePagerDoc.status_date: dt.date | None`:
  - LAST field, default `None`, `compare=True`, `repr=False`;
  - set in exactly two places: `web/lodestar_schedule.document` (:180-245) and
    `reports/session_payload.schedule_from_record` (:477-536);
  - `None` for every Excel list and in all of POLARIS².
- The clock: `self.server.today or dt.date.today()` (server.py:636, unchanged).

**The date conversion.** `status_date = schedule.status_date.date() if schedule.status_date is not None else None`.
- This is the calendar date of the stamp's wall-clock time, with no time-zone arithmetic: `_parse_iso` has already
  dropped any offset (reports/schedule_read.py:441-444 `_parse_datetime`).
- A stamp before 1985 is already `None` there. An unreadable stamp is `None`, plus the reader's note at :1390-1393.
- NEVER `+1 day`. On the operator's file, 2025-02-07T17:00 gives 2025-02-07.
- LODESTAR draws every date at the start of its day, so the line sits 1 day (2.10 pt on the operator's 13-month axis)
  left of MS Project's red line, which is drawn at the end of the day. The shading ends at the same x as the line
  (CHECK.md: done-part end 7,319,305 EMU = line 7,319,305 EMU). That is v1 §2a, accepted by two Fable agents. The ADR
  names it.

**The page's status date** (NEW `page_status_date(st, page)` in `web/onepager_common.py`):
- `page == "compare"`: `st.onepager_current.status_date`, or `None` when CURRENT is empty;
- any other page: `st.onepager.status_date`, or `None`.
- `page` is read the way `lodestar_actions.page_of` (:141-144) reads it.

**The data date** (NEW `data_date(st, page, clock)`): `st.onepager_today`, else `page_status_date(st, page)`, else
`clock`.

**The basis** (NEW `data_date_basis(st, page, today) -> "chosen" | "status" | "clock"`):
- "chosen" when `st.onepager_today is not None`;
- "status" when `page_status_date(st, page) == today`;
- else "clock".

It never claims "status" for a date that is not the status date.

**Where it is decided.** `LodestarHandler._dates(self, page)` returns `(data_date(st, page, clock), clock)`.
- `_studio(page)`: its own page.
- `_preview(page)`: computed on the COPY, AFTER the example is put on it and after a proposed `today` is applied
  (today it is computed at :864, before both).
- `_get`: per route. The `/onepager` studio page and `/export/*/onepager` use "timeline". The `/onepager-compare`
  page and `/export/*/onepager-compare` use "compare". `/api/state` uses its query. `/launch` takes both pages (§4 W9).
- POLARIS²'s `_onepager_dates` (web/app.py:1492-1497) is NOT edited.

**Each case.**

| case | data date | basis words |
|---|---|---|
| one schedule on the Timeline, nothing typed | its status date | "(the file's status date)" |
| one schedule with NO status date (absent, unreadable, pre-1985) | the computer's date | "(the computer's date)": today's bytes |
| Compare, nothing typed | the CURRENT slot's status date (A7) | "(the CURRENT schedule's status date)" |
| Compare, CURRENT is an Excel list or has none, PRIOR a schedule | the computer's date | "(the computer's date)" |
| Compare, CURRENT loaded but not yet mapped (nothing drawn) | the CURRENT's status date: the file is loaded, its date is its own | as above (ruling L7) |
| Compare, CURRENT's status date EARLIER than PRIOR's | the CURRENT's | as above, plus the studio notice W6 (never on the slide) |
| Swap | follows the slots: the new CURRENT's | the swap message names the new date only when nothing is typed and the date moved (W7) |
| an Excel list (either page) | the computer's date, as today | today's bytes |
| the analyst types a date | that date on BOTH pages, through every new load (ADR-0541, W5) | "(set with the Data date control)": today's bytes |
| the analyst clears it | each page returns to its own default (status or clock) | clear message W4; the clear button W3 |
| preview (scrubber drag, demos) | the proposed date, else the copy's default | as above |
| a restored record | the record's `today` is restored as today; each restored derived list gets its record `status_date`; each page then follows the rule | restore sentence W8 |
| a deck that lost its record (rebuild from shapes) | typed: the Title's `today` (unchanged). Not typed: the Title's `status` date on the slot whose date the slide drew. Other slots: none | restore sentence unchanged; the README names the limit (the PRIOR's status date was in the lost record) |
| status date outside the plotted window | `plot_window`'s rule (reports/onepager.py:3455): the axis widens to the date when it is within 183 days of the data; else no line, and the page note says "Data date (…) lies outside the plotted window and is not drawn." | as above |
| status date == the computer's date | the subtitle omits "data date" (made == today, the existing rule) | "(the file's status date)" |
| undo / redo | `lodestar_history.CONTENT` holds the documents. The field survives `held_doc`'s `replace(doc, schedule=None)` (web/lodestar_schedule.py:735-744) | follows |
| POLARIS² (both pages) | unchanged: `_onepager_dates` | unchanged bytes |

**The record (format 4 stays 4).**
- `_list_record` (session_payload.py:224-245): a DERIVED list whose document has a status date writes
  `"status_date": "YYYY-MM-DD"`. A list with none writes NO key. An Excel list never does.
- `schedule_from_record`:
  - an absent key or `null` gives `None`;
  - an ISO date gives that date;
  - anything else is `PayloadError("the record's {slot} schedule carries a status date that is not a date")`. It is
    refused by name and never repaired.
- `_schedule_settings` (:901) adds `("{slot} status date", iso)` when present. `_schedule_from_sheets` (:1037) reads
  it back into the same key.
- The record's top-level `"today"` keeps its meaning: the CHOSEN date or `null`.
- The Title settings (`_record` :893-907): the `"status"` key of F-a, built ONLY when `st.onepager_today is None` and
  the drawn slot's document has a status date.
- `_payload_from_deck.listed()` (:803-829) writes `out["status_date"] = status[slot]` for a MARKED slot named in that
  key. It is validated by `schedule_from_record`, the same single validator.

**Nothing changes for an Excel list or POLARIS².**
- A status date is set only at the two named sites.
- Every new argument of a shared function is keyword-only, and its default writes today's bytes.
- Every new sentence branch fires only when a document in the session carries a status date. POLARIS² never holds
  one (A3).

---------------------------------------------------------------------------------------------------
## 3. Files owned per sub-stage, the oracle and the red-first witness

### DD-a: the document and the record (NUMBERS + LAW 1 census). Builder Opus high; Fable verifier.
Files (by function):
- `reports/onepager.py`: `OnePagerDoc` (:576-630), the field.
- `web/lodestar_schedule.py`: `document` (:180).
- `reports/session_payload.py`: `_list_record`, `schedule_from_record`, `_schedule_settings`, `_schedule_from_sheets`,
  and `restore_payload`'s sentence (:1224-1256; the words W8; it reads `getattr(doc, "status_date", None)` on the
  restored documents itself: reports/ imports no web/ module).
- `web/onepager_actions.py`: `_record` (Title `status`) and `_payload_from_deck` (reads it).
- NEW `tests/reports/test_status_date_record.py`.
- The two re-pins of §6.

Oracle (independent of `schedule_read`):
- a std-lib `xml.etree.ElementTree.iterparse` of `<StatusDate>`, the date part;
- MPXJ `ProjectProperties.getStatusDate()` on the committed `00_REFERENCE_INTAKE/mpp/Large_Test_File.mpp` through
  a Java-gated test (DD-MAP's `StatusProbe.java` pattern). A SKIP of it on CI is a finding (R-85's rule).

Red-first witnesses (each red on the pristine tree):
- T1 `document(...).status_date` == the oracle on the golden LTF, LTF2, Hard_File_updated, TP1 and the converted
  twin. It is `None` for jacked_up_schedule_1.xml, a hand-built 1984 sentinel, and "20260305". Red: AttributeError.
- T5r a record round trip through the JSON, PDF and XLSX doors, Timeline and Compare: the restored document carries the
  status date. Red: `None`.
- T6 the key is written only when present; `null` and an absent key read as `None`; a non-date is refused by name; the
  LAW 1 census runs on a STATUS-BEARING record (the existing census at test_session_payload_schedule.py:866-871 runs
  on a session with none and is blind to the key).
- T10 rebuild-from-shapes: a status-default deck with its custom-XML part removed restores the drawn date on the drawn
  slot. Red under the mutant "the Title carries no `status`" (that is exactly the attack's prototype:
  `tl-default-norecord … onepager_today=None`).
- T11 the Title carries `status` only when nothing is typed and only for the drawn slot; never on an Excel list's
  deck; never on POLARIS²'s. The census at test_deck_fallback_schedule.py:745 widens to `| {"derived", "status"}` (a
  named EDIT) and is run on a status-bearing schedule deck, which today it never sees.
- Existing witnesses that must turn green UNEDITED once the Excel door carries the key (§6 item 2).

### DD-b: the seam and the words (NUMBERS line). Builder Opus high; Fable verifier. Same worktree, after DD-a.
Files (by function):
- `web/onepager_common.py`: NEW `page_status_date`, `data_date`, `data_date_basis` and the three basis constants.
- `lodestar/server.py`: `_dates`, `_studio`, `_preview`, `_get`.
- `web/onepager.py`: `today_words` (:525), `slide_sentences` (:754); keyword-only `basis: str = ""`.
- `web/onepager_compare.py`: `slide_sentences` (:843); keyword-only `basis`.
- `web/lodestar_studio.py`:
  - `timeline_model` :384 and `compare_model` :482 (pass `basis`);
  - `_scrubber` :843 and `main_region` :1546 (the clear button);
  - the help card :2654-2658;
  - `studio_state` :2726 (new keys `dataDateBasis`, `dataDateDefault`; `dataDateChosen` kept).
- `web/static/lodestar_studio.js`: palette :800 and tour :996 read `S.dataDateDefault`.
- `web/lodestar_launch.py`: `lodestar_launch_html` :119-130, the tile.
- `web/onepager_actions.py`: `set_today` (:368) and `swap_compare` (:456) messages.
- NEW `tests/lodestar/test_lodestar_status_date.py`.

Oracle:
- THE TYPED-DATE DECK on the same server and the same file, 2025-02-07 typed. Its geometry was checked by two Fable
  agents against MS Project's own screen (CHECK.md: line x = 7,319,305 EMU = 2025-02-07).
- The hand arithmetic of x(date) on the axis.
- Never the code under test.

Red-first witnesses:
- T2 Timeline default: fixed clock 2026-09-01, the committed .mpp through the real bridge, and the golden LTF XML,
  nothing typed. Expect:
  - `dataDate 2025-02-07` and `dataDateBasis "status"`;
  - takeaway "(the file's status date)";
  - layout `today_x` not None;
  - a PPTX 'Data date' line shape;
  - subtitle "data date 2025-02-07".

  Red: `2026-09-01`.
- T3 (rewritten, F-c): the default deck vs the typed deck. Every member is byte-equal except `customXml/item1.xml`
  and `ppt/slides/slide1.xml`. Those two are equal after replacing the Title `descr` JSON and the record by their
  decoded forms with `today` and `status` removed. Same for the PDF (page content streams equal; the attachment
  compared decoded). Red: no line on the default deck.
- T4 Compare: PRIOR LTF (2025-02-07) and CURRENT LTF2 (2025-03-10) give 2025-03-10. Swap gives 2025-02-07, and the swap
  message says it. A typed date is untouched by Swap. CURRENT Excel with PRIOR a schedule gives the clock. CURRENT
  earlier than PRIOR shows the W6 notice. Red: clock.
- T5s the server half of T5r: export with nothing typed, then a new session, then restore without the file. The result
  is the same `dataDate`, basis "status" and sentence W8. A Compare restore followed by Swap gives the PRIOR's date.
  Clearing a typed date after a restore returns to the file's date.
- T7 the words:
  - W1-W4, W7-W10 on a status page; today's bytes on an Excel-list page;
  - `dataDateDefault`;
  - the JS palette and tour under `node --check`, plus ONE browser check through
    `tests/web/browser_chrome.chrome_kwargs()`.
- T8 the POLARIS² census (AST): `status_date=` in an `OnePagerDoc(...)` / `replace(...)` call appears only in
  `web/lodestar_schedule.py` and `reports/session_payload.py`. `web/app.py` imports none of the three new functions.
  Mutation: add `status_date=` to `parse_numbered_workbook`'s document; it must go red by name.
- T9 TP5_LongSpan_Synthetic.xml (status 2026-01-16, 402 days after its last task) draws no line, and the note names
  2026-01-16.

MUTANTS the verifiers must see red BY NAME:
- `data_date` ignores the status date (T2);
- `data_date` takes the PRIOR's (T4);
- `+1 day` in the conversion (T1, T3);
- `_list_record` drops the key (T5r);
- the Excel door drops it (the §6 item 2 witnesses);
- the Title drops `status` (T10);
- the Title writes `status` under a typed date or for the PRIOR (T11);
- the words always read "computer's date" (T7);
- `status_date` set on an Excel list (T8);
- `_preview` computes the date before the example or proposal (T7's preview case).

### Carry-in (the lead)
- Archive rebuild (`python tools/lodestar/build_lodestar.py`) and the py3.10 job.
- `lodestar/README.md` :14 and :95.
- CONTRACT: a new G entry (the rule, the record key, the Title key, the named limits, L1's reading of G10 / G49).
- The ADR, with this premise table and what fell (QC-3).
- render-verify on the operator's own file: PPTX via LibreOffice, PDF and the studio, beside MS Project's screenshot.

---------------------------------------------------------------------------------------------------
## 4. Words on the page and the slide (defaults; the operator co-decides)

- W1 takeaway, Timeline: "… the data date is 2025-02-07 (the file's status date)".
- W2 takeaway, Compare: "On this slide the data date is 2025-03-10 (the CURRENT schedule's status date)."
- W3 the clear control where the page has a status date:
  - scrubber "File's status date";
  - palette "Use the file's status date".

  On a page without one, today's "Computer's date" / "Use the computer's date". No second button: to draw today,
  type it.
- W4 clear message, when a document in the session has a status date:

  > "Data date cleared — on this page the red line is drawn at the file's status date, 2025-02-07; each page follows
  > its own schedule's status date, or the computer's date where it has none."

  Otherwise it is today's bytes.
- W5 a typed date stays when a new schedule is loaded (ADR-0541; unchanged).
- W6 studio notice (never on the slide):

  > "The CURRENT schedule's status date (2025-02-07) is earlier than the PRIOR's (2025-03-10). The data date follows
  > the CURRENT schedule — Swap if the roles are reversed."
- W7 swap message, only when nothing is typed and the date moved:

  > "Prior and current swapped. The data date is now the CURRENT schedule's status date, 2025-02-07."
- W8 restore sentence. When the record's `today` is null and a restored or held document has a status date, the part
  "The computer's date … applied to both pages" becomes:

  > "No data date was set in the export: each page draws its schedule's status date (this page 2025-02-07), or the
  > computer's date. Marking CUI applied to both pages."

  Otherwise it is today's bytes.
- W9 launch tile:
  - one value on every loaded page: "2025-02-07 · file status date";
  - the pages differ: "Timeline 2025-02-07 · Compare 2025-03-10";
  - "set by you" and "computer date" as today.
- W10 help card: "Until you set one it is the schedule's status date — or, for a list or a schedule without one, the
  computer's date." Tour: "The data date is the file's status date until you set one."
- W11 THE SLIDE: no new words. The subtitle reads "Prepared … · data date 2025-02-07 · …" and the legend reads
  "Data date (2/7/25)", as on the operator's own typed deck. Both equal their source, the file's StatusDate (ruling L6).

---------------------------------------------------------------------------------------------------
## 5. Pins that move, BY NAME
1. `tests/reports/test_onepager_deck_exports.py::test_a_fitting_deck_exports_the_old_bytes[pptx]`, `[pdf]` and `[xlsx]`
   (`F3_DIGESTS` :355-359). Only the two `large-test-file-*` cases move. The per-case
   `data == _old_export(...)` holds. RE-PIN SHAPE (A11's note, ruling L9):
   - `F3_DIGESTS` becomes the 52435142 program's digest over every K = 1 case EXCEPT the two LTF cases, re-printed on
     a `git archive 52435142` copy (its printer `scratch/Px-builder/probes/q6_head_f3.py` is NOT at
     `build/scratch/Px-builder/probes/`: its location is UNVERIFIED; the builder re-derives an equivalent and commits
     nothing from scratch);
   - the two LTF cases are pinned by a second oracle: the 52435142 export with exactly the `status_date` record key
     (and the Excel settings row) added, compared decoded.
2. Existing guards that go RED if the Excel half is skipped, and GREEN UNEDITED when it is built (not re-pinned):
   - `tests/reports/test_session_payload_schedule.py::test_a_values_row_is_eleven_cells_where_its_last_extra_is_blank`;
   - `tests/reports/test_session_payload_schedule.py::test_a_numbered_settings_series_of_ten_or_more_is_read_in_number_order`
     (the Hard_File_updated case; its exact parameter id is UNVERIFIED);
   - `tests/lodestar/test_lodestar_restore_api.py::test_a_schedules_export_restores_through_lodestars_one_door[xlsx]`.
3. EDITED (gains a name; does not fail):
   - `tests/reports/test_session_payload_schedule.py` :866-871 `program` gains `"status_date"`;
   - `tests/reports/test_deck_fallback_schedule.py` :745 gains `"status"`.

   Each is paired with a new run on a status-bearing session (T6, T11), else the edit blinds the guard.
4. `tests/lodestar/test_lodestar_pyz.py`: rebuild.
5. WATCH (no date pinned; words may grow by bytes):
   - `tests/lodestar/test_lodestar_schedule_page.py::test_an_answer_for_the_largest_pair_stays_within_its_bound`;
   - `tests/lodestar/test_lodestar_schedule_actions.py` (the SSI pair);
   - `tests/lodestar/test_lodestar_server.py` `_needs_large`.
6. STAY UNEDITED and green (Excel-list, empty and POLARIS² guards):
   - tests/web/test_onepager_data_date.py, test_onepager_source.py, test_onepager_page.py,
     test_onepager_compare_page.py and test_dd_line_ledger.py;
   - tests/reports/test_record_2_2.py;
   - tests/reports/test_deck_fallback_schedule.py::test_an_excel_lists_deck_gains_no_key;
   - tests/lodestar/test_lodestar_data_date.py, test_lodestar_launch.py (:168) and test_lodestar_studio_api.py
     (:225, :338).

---------------------------------------------------------------------------------------------------
## 6. UNVERIFIED, and what would settle each
- A7 "most recent version" = the CURRENT role. Settled by the operator's answer (§8 Q1).
- A8 MS Project's own fallback when the status date is NA. Settled by MS Project on the operator's machine: a file
  with Status Date "NA", looking at where the red line is drawn.
- A 00:00 status stamp (no instance in 72 files). Settled by one such file in MS Project.
- Every `*_browser.py`, `test_lodestar_py310.py` and `test_lodestar_pyz.py` under the change: NOT RUN by the attack.
  Settled at carry-in.
- The F3 52435142 printer's location, and the Hard_File_updated parameter id (§5).
- The 1-day / 2.10 pt offset from MS Project's line. It is measured on ONE axis (the operator's 13 months); on a
  shorter axis it is wider. Settled by render-verify beside the screenshot at carry-in.
- A selection narrower than the file's span puts the line outside the window more often (attack (b)): not measured
  per mapping.
- The estimate: DD-a about half a day, DD-b about half a day of builder time. UNVERIFIED.

---------------------------------------------------------------------------------------------------
## 7. Rulings the lead must make (yes / no, with my default)
- L1 Does the RECORD (custom XML, PDF attachment, Excel settings) carry every derived list's status date, even when
  the slide draws another date (the PRIOR's; a typed date)? Read as a G10 amendment: a project date, not one of G35's
  nine properties, from a file whose drawn rows the record already carries. DEFAULT YES. NO = the record carries only
  the drawn date. Its cost: after a restore, Swap and clear fall back to the computer's date, with true words.
  Sub-question: is this the lead's to rule, or the operator's, as G49 was? DEFAULT the lead's (a date cannot carry a
  name; G49 was about a name).
- L2 Does the Title alt text carry ONLY the drawn status date (key `status`, the drawn slot, only when nothing is
  typed), so that a deck that lost its record restores the date it drew (F-a)? DEFAULT YES. NO = the limit is named in
  the README; that deck restores at the computer's date.
- L3 Is `OnePagerDoc.status_date` `repr=False` (G36's reason)? DEFAULT YES.
- L4 Is ADR-0541 amended in words: ONE setting, a per-page DEFAULT, so two dates may be live at once when nothing is
  typed? DEFAULT YES (forced by the operator's Compare rule).
- L5 Is the W6 reversed-roles notice built (studio only)? DEFAULT YES.
- L6 Does the slide get no new words (W11)? DEFAULT YES.
- L7 Does an unmapped CURRENT's status date already set the Compare date? DEFAULT YES.
- L8 Does the pre-existing orphan legend entry (a "Data date (…)" key with no line when the date is outside the window,
  reports/onepager.py:4217, Compare :1933; it moves POLARIS²'s shared layout) stay OUT of DD and go to the backlog?
  DEFAULT YES.
- L9 Is the F3 re-pin split as in §5 item 1 (the 52435142 digest kept for the other cases, the LTF pair pinned by
  "old bytes plus exactly the key")? DEFAULT YES.
- L10 Are DD-a and DD-b sequential in ONE worktree (both edit `web/onepager_actions.py`, in different functions)?
  DEFAULT YES.

---------------------------------------------------------------------------------------------------
## 8. Questions only the operator can answer (plain words)
- Q1 "When you compare two files, I will start the red line at the status date of the file in the CURRENT slot (if
  you press Swap, it follows). Is that what you meant by 'the most recent version' — or do you want the later of the
  two files' status dates, whichever slot it is in?" (default: the CURRENT slot)
- Q2 "If a file has no status date, the line starts at today's date, as now. MS Project uses its own 'Current Date' in
  that case, but LODESTAR cannot read that date from the file. Is today's date all right?" (default: yes)
- Q3 "If the CURRENT file's status date is earlier than the PRIOR's, should the studio show a warning that the slots
  may be swapped?" (default: yes)
- Q4 (optional) "The slide says 'data date 2/7/25' exactly as when you type the date. Do you want it to say that this
  date came from the file?" (default: no change to the slide)
