# ATTACK-DD — the plan attacker's report on DESIGN-DD (R-84 (3)), QC-3

Attacker: DD-ATK, 2026-12-10. Tree under attack: `wt/OP` at `c664873d` (read only; `git status` clean, nothing
tracked edited). Every probe lives in `dd/probes/DD-ATK/`. Executed prototype: a SCRATCH COPY of the tree,
`dd/probes/DD-ATK/tree/` (00_REFERENCE_INTAKE symlinked read-only), with the design's default built as six
env-gated lines (`grep -rn "DD-ATK PROTOTYPE" dd/probes/DD-ATK/tree/src` lists them):
- `OnePagerDoc.status_date: dt.date | None = None`, last field (reports/onepager.py, after `schedule_digest`);
- `web/lodestar_schedule.document` sets it from `schedule.status_date.date()` (gate `DDP_FIELD`);
- `reports/session_payload._list_record` writes `"status_date"` for a derived list that has one, and
  `schedule_from_record` reads it back (gate `DDP_RECORD`) — the PPTX/PDF/JSON door only: the EXCEL door
  (`_schedule_settings` / `_schedule_from_sheets`) is NOT prototyped;
- `lodestar/server.py LodestarHandler._dates(page)`: when nothing is typed, Compare -> `st.onepager_current.
  status_date`, else `st.onepager.status_date`, else the clock; `_studio`, `_preview` pass their page, `_get`
  passes "compare" for any path containing `onepager-compare` (gate `DDP_DEFAULT`).
The words (today_words / basis / launch tile / JS) are NOT prototyped: a test that pins only the words
"(the computer's date)" on a status-bearing schedule would move under the design but not under this
prototype — listed separately in (c) from a grep.

---------------------------------------------------------------------------------------------------
## 1. The design's own premises A1-A11

Probe outputs (all in `dd/probes/DD-ATK/`): `census.txt` (72 committed schedules), `mpxj-status-all.txt` (MPXJ on 29
.mpp), `route-pristine.txt` / `route-proto.txt` (the real routes), `geom.txt` (default vs typed deck),
`polaris.txt` (POLARIS²'s routes), `f3-pristine.tsv` / `f3-proto.tsv` (F3 split by case), `runs/*/SUMMARY.txt`
(test files in the copy), `norec/` (decks with the record removed). Commands: each `.py` / `.sh` there; python as
the task prescribes (PYTHONPATH=<tree>/src:<tree>/tests[:<tree>/tests/lodestar|reports]).

| # | premise | command | printed line (abridged) | verdict |
|---|---|---|---|---|
| A1 | reader `status_date` == the file's | `census.py all-list.tsv` (std-lib iterparse of `<StatusDate>` vs `schedule_read.read_mspdi`) on 43 committed XMLs + 29 committed .mpp converted by the repo's own `MpxjToMspdi` (`convert_all.sh`); `StatusProbe` (MPXJ `getStatusDate`, DD-MAP's class) on the 29 .mpp | 67 of 72 carry a StatusDate; `raw==reader:True` on all 67; MPXJ `getStatusDate` == converted XML == reader on 29/29 (e.g. `mpp/Large_Test_File.mpp \| StatusDate=2025-02-07T17:00`; `Jacked Up Schedule 1.mpp \| StatusDate=null` -> no element written -> reader None) | SURVIVED (67/67 agree, 5 files have none; MPXJ never invents one) |
| A2 | today's record cannot carry a status-derived date | `probe_route.py` on the pristine tree, committed .mpp through the real bridge, clock 2026-09-01 | `T3 timeline export: rec_today=None \| rec_status_date=ABSENT`; `R3 timeline restore ... schedule.status_date=None`; `R1 api compare: dataDate=2026-09-01` | SURVIVED |
| A3 | POLARIS² never holds a document with a status date | `probe_polaris.py` (FastAPI TestClient on `create_app`, prototype copy): a LODESTAR format-4 xlsx, the committed .mpp, a format-4 Timeline and Compare pptx, each to `/onepager/upload` and `/onepager-compare/upload` | every case `slots derived={'onepager': None, 'onepager_prior': None, 'onepager_current': None}`; msgs "That workbook is a LODESTAR export, not a list …", "not a valid .xlsx file (bad zip)", "That is a PowerPoint, not a list …"; POLARIS²'s onepager routes hold no restore route | SURVIVED (now executed, not only read) |
| A4 | every LODESTAR data date passes `LodestarHandler._dates` | grep `date.today\|datetime.now\|datetime.today\|localtime\|utcnow\|time.time()` over src (engine/ai excluded) + `new Date()\|Date.now` over web/static | `lodestar/server.py:636` (the only clock in LODESTAR code); `lodestar/mpp_bridge.py:1577` is a conversion timer; `web/state.py:1435` / `web/app.py:1496` are POLARIS²'s; the four LODESTAR scripts (`server.py:201-205 STATIC_ASSETS`) call no clock | SURVIVED. Line drift: `_studio` calls `_dates` at :823, `_preview` at :864, `_get` at :920 (design: :821, :856, :918) |
| A5 | the date part of the stamp is the date MS Project shows | census time parts | 64 stamps at 17:00, `TP2_Bridge_4x10_Calendar.xml` 07:00 (x2), `NEGFLOAT_SubDay_Probe.xml` 08:00; NO 00:00 stamp in 72 files; no offset anywhere | SURVIVED for 17:00 (operator's toolbar), 07:00/08:00 start-of-day stamps put MS Project's line at LODESTAR's x(date) exactly; a 00:00 stamp stays UNVERIFIED (no instance) |
| A6 | x(status date) reproduces the typed-2025-02-07 geometry | `probe_geom.py` (prototype copy; committed .mpp, default deck vs deck with the same date typed; Compare LTF/LTF2 vs 2025-03-10 typed) | `members 19 vs 19; byte-equal 17; differ ['customXml/item1.xml', 'ppt/slides/slide1.xml']`; `record differences = ["/lodestar/today: 'None' vs '2025-02-07'"]`; slide1.xml `equal after normalising the settings today: True` | SURVIVED in substance — FELL as the design states its check: T3 "default slide1.xml byte-equal to the typed deck's" can NEVER pass: slide1.xml carries the Title shape's alt text `LODESTAR slide: {… "today": null …}` (`reports/pptx.py:201 SETTINGS_DESCR`, written from `web/onepager_actions.py:_record` :893-902). T3 must compare slide1.xml with that one key normalised (and the record with `today` excepted) — else a correct build is red, or the builder "fixes" the alt text to pass it |
| A7 | "most recent version" = the CURRENT role | none possible (operator's word) | — | UNDECIDED — the operator's. One argument the attack found FOR the lead's reading: the CURRENT's bars are drawn from the CURRENT file; a data date taken from a newer PRIOR would claim progress through a date the CURRENT file never reported (LAW 2). W6's notice is the right guard for the counter-case |
| A8 | no status date -> the computer's date matches MS Project | none possible (no MS Project) | MPXJ writes `CurrentDate` = the conversion clock (census: `CurrentDate '2026-12-10T17:39:48'` on Jacked Up 1), so the file's own Current Date is not even readable through the bridge | UNDECIDED (UNVERIFIED; it needs MS Project) |
| A9 | a defaulted last field moves no Excel-list byte / repr | the field compiled in with every gate OFF: `run_tests.sh proto-off` (deck_exports, session_payload_schedule, restore_api); gates ON: the POLARIS² guards + record_2_2 + every Excel-list LODESTAR file (below) | `proto-off`: 30 passed / 94 passed / 15 passed; `test_record_2_2.py 22 passed`, `test_onepager_data_date.py 7 passed`, `test_onepager_source.py 61`, `test_onepager_page.py 10`, `test_onepager_compare_page.py 18`, `test_dd_line_ledger.py 36`; F3's 33 non-schedule-status cases byte-identical in pptx/pdf/xlsx | SURVIVED |
| A10 | format 4 needs no bump; older readers ignore the key | `probe_record.py` with the head's own src on the prototype's decks (record carries `status_date`) | `[head] … Restored the Timeline slide … The computer's date and marking CUI applied to both pages. \| onepager_today=None` (Compare the same) | SURVIVED for the head. But the design's §2d example FELL: the operator's 12-05 dev archive (`git show ab48e3ec:lodestar/LODESTAR.pyz`) does NOT "ignore the key and draw the computer's date" — it refuses both decks: `Nothing restored from timeline.pptx: a values row of the record's list schedule is wider than eleven cells.` — G1's twelfth (done-part) cell, before any DD key is read. Not DD's doing; the sentence in §2d / the ADR must not say it |
| A11 | only the two large-test-file F3 cases move | `probe_f3.py` on pristine and prototype, per case sha256 of pptx/pdf/xlsx | 39 cases, 35 at K = 1; moved: `large-test-file-Plng Pkg … ['pptx', 'pdf']`, `large-test-file-Honeycutt … ['pptx', 'pdf']`; every other case equal (both 30-task schedule cases have status None) | SURVIVED (xlsx stays only because the Excel door is not prototyped; under the design it moves for the same two cases). The per-case `data == _old_export(...)` assertion held — only the digest moved. NOTE: F3_DIGESTS' provenance is "the program at 52435142"; after DD the two LTF cases equal nothing 52435142 wrote, so the re-pin must keep the 52435142 digest over the 33 others and pin the two LTF cases separately (else the pin's independence silently ends) |

---------------------------------------------------------------------------------------------------
## 2. What the design did NOT list

### (a) the real route — the status date reaches the place the design reads it: YES, every step
`route-pristine.txt` (head) and `route-proto.txt` (prototype), committed `.mpp` files through the real bridge, clock
2026-09-01, nothing typed:
- Timeline upload `Large_Test_File.mpp`: `schedule.status_date=2025-02-07 17:00:00` (unmapped AND mapped). Proto:
  `dataDate=2025-02-07`, export `rec_status_date=2025-02-07`, subtitle `Prepared 2026-09-01 · data date 2025-02-07 ·`.
- Compare PRIOR LTF / CURRENT LTF2: proto `C3 api compare: dataDate=2025-03-10` while `C3 api timeline: dataDate=
  2025-02-07` (two data dates live at once — see (g)). Swap: `2025-02-07`; swap back `2025-03-10`.
- Second file dropped on CURRENT (Hard_File_updated): `2026-08-11` — note the new CURRENT is UNMAPPED (`items=0`),
  so the Compare slide takes a date from a file of which nothing is drawn yet; true, but worth W-words.
- A CURRENT with no status date (Jacked Up Schedule 1.mpp): `dataDate=2026-09-01` (the clock).
- Restore (no file): Compare `2025-03-10`, then Swap `2025-02-07`; Timeline `2025-02-07`; undo across the
  restore `2025-02-07`. Head: every one of these is the clock.
- Undo history: `web/lodestar_schedule.py:735-744` (`held_doc`) DROPS the schedule of a capture past the four held
  (`replace(doc, schedule=None)`). A design that read `doc.schedule.status_date` would lose the date on such an
  undo; the design's document FIELD survives `replace` — the design is right to put it on the document. Keep it so.

### (b) every committed schedule's status date (`census.txt`, `mpxj-status-all.txt`)
- 72 schedules (43 XML incl. 11 .gz goldens, 29 .mpp converted): 67 carry a status date, 5 do not
  (`tests/fixtures/mspdi/jacked_up_schedule_1.xml`, `_2.xml`, `_2_with_deadline.xml`; `mpp/Jacked Up Schedule 1.mpp`,
  `mpp/Jacked up Schedule 2.mpp`).
- Outside the file's own active non-summary task span: 2 sources (3 files): `Hard_File` (2026-07-07, one day before the
  first task, golden XML and .mpp) — drawn (within `plot_window`'s 183 days, `reports/onepager.py:3473`);
  `TP5_LongSpan_Synthetic.xml` (2026-01-16, 402 days after its last task) — NOT drawn; the page note names it.
  A selection's span is narrower than the file's: for a mapped slide the line can fall outside more often (UNVERIFIED
  per mapping; the operator's file is inside).
- .mpp (MPXJ reader) vs the XML the reader gets: 0 differences in 29. Time zone: none (MPXJ LocalDateTime, no offset
  in any file; `_parse_iso` would drop one). 17:00 vs 08:00: never changes the DATE in this population.

### (c) existing tests and pinned populations that move (prototype copy, one file at a time, `runs/proto-on*`)
34 files run, gates ON. MOVED (each GREEN with the gates OFF, `runs/proto-off`, so the prototype is the cause):
1. `tests/reports/test_onepager_deck_exports.py::test_a_fitting_deck_exports_the_old_bytes[pptx]` and `[pdf]` —
   NAMED by the design. (`[xlsx]` moves under the full design with the Excel door.)
2. `tests/reports/test_session_payload_schedule.py::test_a_values_row_is_eleven_cells_where_its_last_extra_is_blank`
   and `::test_a_numbered_settings_series_of_ten_or_more_is_read_in_number_order[Hard_File_updated, 138]` — NOT named
   (the design lists this file as STAY). Cause: both restore through the EXCEL door and compare with
   `_as_restored(live)`; `status_date: None != datetime.date(2026, 3, 31)` (TP1) / `2026-08-11` (Hard_File_updated).
3. `tests/lodestar/test_lodestar_restore_api.py::test_a_schedules_export_restores_through_lodestars_one_door[xlsx]` —
   NOT named; same cause (`2026-03-31`).
These three are not to be re-pinned: they are EXISTING guards that the Excel half of §2d is done — they go green
when `_schedule_settings` / `_schedule_from_sheets` carry the key, and red if that half is skipped. The design
should name them as T6's witnesses (they are red-first today against a half-built record).
STAYED (green under the prototype): test_record_2_2 (22), test_lodestar_data_date (1), test_lodestar_launch (5),
test_lodestar_schedule (28), test_lodestar_schedule_actions (44 — the SSI pair: WATCH holds), test_lodestar_schedule_words
(109), test_lodestar_schedule_card (24), test_lodestar_studio_api (27), test_lodestar_studio_schedule_controls (51),
test_lodestar_progress_page (83), test_lodestar_bounds (12), test_lodestar_intake (38), test_lodestar_surface_uid (26),
test_lodestar_unique_id (5), test_lodestar_deck_page (3), test_lodestar_review_findings (29), test_lodestar_deck_studio
(13), test_lodestar_change_log_complete (6), test_lodestar_page_hygiene (13), test_lodestar_schedule_page (539 — incl.
the largest-pair bound: WATCH holds), test_lodestar_server (197), reports: test_onepager_progress_layout (99),
test_onepager_schedule_shapes (8), test_onepager_schedule_tables (15), test_onepager_deck_layout (23),
test_onepager_page_space (203).
WORD pins (not prototyped; grep `computer's date|computer date|Computer's date|dataDateChosen|Use the computer` in
tests/lodestar, tests/reports): test_lodestar_launch.py:168 ("nothing aboard"), test_lodestar_studio_api.py:338,
test_lodestar_data_date.py:66/73 — every one on an empty or Excel-list session: none moves under the design.
NOT RUN (UNVERIFIED): every `*_browser.py`, test_lodestar_pyz.py (moves by construction: rebuild), test_lodestar_py310.py.

### (d) POLARIS² — nothing moves
Gates ON in the copy: tests/web/test_onepager_data_date.py 7 passed, test_onepager_source.py 61, test_onepager_page.py 10,
test_onepager_compare_page.py 18, test_dd_line_ledger.py 36, tests/reports/test_record_2_2.py 22; plus `probe_polaris.py`
(A3). HOLDS — with the limit that the prototype never touched `web/app.py`, as the design does not.

### (e) LAW 1 — the most important question asked: does showing the status date contradict a pinned rule? NO.
G35's NINE project properties are Title, Subject, Author, Company, Manager, Category, Keywords, Comments and the
project Name (`tests/lodestar/schedule_page.py:131-141 PROPERTIES`; CONTRACT.md:600-603). The status date is not one
of them, no test or CONTRACT line names it, and no census in tests/lodestar or the record tests looks for dates
(grep: the only date regex is `test_lodestar_schedule_page.py:1632`, a subtitle reader). Showing it adds nothing of
an unselected task or field to the slide: it is the same line and subtitle a typed date already draws.
BUT the design's RECORD puts a status date in the export where the SLIDE DOES NOT SHOW IT — measured:
`route-proto.txt C5 compare export: … prior_sd=2025-02-07 | current_sd=2025-03-10` while the slide draws 2025-03-10;
and §2d writes the key whatever is typed (it must, for "clearing a typed date after a restore returns to the file's
date"), so under a typed date the file's own status date leaves although no slide shows it. The build's precedent for
exactly this shape is G49 (CONTRACT.md:756-763: the target's name "leaves only while the target is a DRAWN row …
drawn implies named on the slide already, so nothing new leaves") and G10 (CONTRACT.md:211-213: the record carries the
drawn rows, the selected fields' values and the slack values — an enumeration the status date is not in). A RULING:
(i) accept it (a project date is not a G35 property; say so in CONTRACT and the census), or (ii) write the key only
for the date the slide draws (the CURRENT's on Compare, the list's on the Timeline, and only while nothing is typed) —
which costs T5's "Compare restore then Swap -> the PRIOR's" and "clear after restore -> the file's date". Not the
attacker's to choose.

### (f) the record in the head's reader and in the released 2.4.0
- head (c664873d): ignores the key — `Restored … The computer's date … applied to both pages` (A10).
- released 2.4.0 (`git show origin/main:lodestar/LODESTAR.pyz`, VERSION "2.4.0", FORMATS (1, 2)): `Nothing restored
  from timeline.pptx: the record is format 4; this program reads formats 1 and 2.` — the same answer with or without
  the key (an Excel list's record never gets the key, so 2.4.0's format-2 decks do not move).
- the operator's installed 12-05 dev archive (ab48e3ec): refuses for the 12th cell (A10's row).

### (g) further findings the design did not list
- G-1 (LAW 2, design text FELL): §1d "Rebuild-from-shapes … reads no date at all (a typed date is lost there today
  too)" and §2d "A deck that LOST its record … restores at the computer's date — the existing limit for a typed date
  too" are FALSE. `web/onepager_actions.py:870` (`_payload_from_deck`) reads `settings.get("today")` from the Title
  shape's alt text, so a TYPED date survives. Executed (`norec/`, record removed, head and prototype alike):
  `tl-typed-norecord.pptx: … Data date 2025-02-07 … applied … Rebuilt from the deck's shapes … onepager_today=2025-02-07`
  but `tl-default-norecord.pptx: … The computer's date … onepager_today=None` although that deck's subtitle says
  "data date 2025-02-07". DD therefore CREATES a new loss: a status-default deck rebuilt from its shapes draws the
  restore day's clock. Fix options (a ruling: either moves the Title alt text of every status-bearing schedule deck):
  carry the drawn date's basis in the settings blob (`_record` :893-902) and read it at :870, or name the limit.
- G-2 (LAW 2 words): the data date is no longer ONE value for the session when nothing is typed — measured
  `C3 api compare 2025-03-10` beside `C3 api timeline 2025-02-07`. Sentences written for ADR-0541's single value
  become ambiguous or false: the launch tile (`web/lodestar_launch.py:121-130`, "the data date in force", the design
  feeds it the Timeline's) is false for Compare; the restore sentence "… applied to both pages"
  (`reports/session_payload.py:1226`, the design's W8) would apply a Timeline file's status date to a Compare page
  that draws its CURRENT's. The words must say which page's date, or the tile must carry both.
- G-3 (TEST spec): T3 as written cannot pass (A6's row) — rewrite before the builder runs it.
- G-4 (TEST spec): the Excel-door witnesses already exist (c.2, c.3) — name them; do not re-pin them.
- G-5 (F3 provenance): A11's NOTE.
