# DD-A2 — attacker, lane DD round 2, session 18 (lead A184). Model: Opus 5.5 (every agent Opus 5.5; Fable spent until 2026-12-17 05:00Z)
Started 2026-12-12 15:48Z. T = $B/wt/DD (detached ba09ff5), read-only. Scratch $B/scratch/DD-A2/.
## Progress
- 15:48Z read _COMMON-S18/S17/S16, STAGE-RULES, lanes/DD2.md. Next: rulings, DESIGN-DD-v2, ATTACK-DD, DESIGN-DD, RS notes.
- 15:58Z read rulings A184 + A183 whole; A181 R-74…R-100 whole (R-84/86/88/90/94/96/98 bear); A182 R-101…R-110, R-113, R-115,
  R-126…R-129 (R-103/105/110 N3 bear) — the rest of A182 by header only (print hotfix / C' calendar shapes: not DD's seams).
  DESIGN-DD-v2, ATTACK-DD, DESIGN-DD (v1) whole; RS-B, RS-V1 notes.
- IMPORT TRAP proved: `cd T; PYTHONPATH=T/src:T/tests python -c "import schedule_forensics as s; print(s.__file__)"` ->
  /tmp/claude-0/s/670510468272/scratchpad/build/wt/DD/src/schedule_forensics/__init__.py
## STEP 1 re-anchor (T = ba09ff5; v2 was measured on c664873d, an ancestor). `git log c664873d..HEAD -- src/`: 7 commits
  (c0ecd6b lanes S+X, 22614e1 C', ad6bfeb/13054b3 main merge, ace4c94 CONV, 3af3cf2 JOIN, 2a9e2f7 RS).
  Files v2 names, diffstat since c664873d: lodestar_schedule.py +91/-12 (C': unshaded_why/_shading; document() UNCHANGED in
  body); session_payload.py +98/-37 (lane S: E-14-F1 judge-before-touch, R-94 `_iso` shape check, R-105 KEPT_CUI, R-103
  absent marking = CUI; restore sentence's `applied` list changed); server.py +48/-12 (lane S _may_get, lane X xlsx marking;
  `_dates` UNCHANGED); lodestar_studio.py +118/-5 (C' _unshaded_notices, RS _restored_notices/restored_shading, lane X tour);
  lodestar_actions.py +20/-6 (restore sentence to the landed page's banner; marking refusal). UNCHANGED since v2:
  onepager_actions.py, onepager_common.py, onepager.py, onepager_compare.py, lodestar_studio.js, lodestar_launch.py,
  reports/onepager.py, reports/onepager_compare.py, pptx.py, lodestar_history.py.
  NEW LINE NUMBERS (by name, grep): server.py `_dates` :657 (clock :662, the ONLY LODESTAR clock — grep of date.today/now
  over src: server.py:662, web/state.py:1435, web/app.py:1496 = POLARIS²), `_studio` :846, `_preview` :882 (`_dates` at :890,
  before the example/proposal), `_get` :944 (launch :948-953); lodestar_schedule.document :193; OnePagerDoc :576 (schedule
  :621, schedule_digest :622 last field); session_payload `_list_record` :260, `build_payload` :359, `schedule_from_record`
  :513, `_iso` :617, `_schedule_settings` :937, `payload_from_sheets` :991, `_schedule_from_sheets` :1073, `restore_payload`
  :1199, `_window` :1320; onepager_actions set_today :368, swap_compare :456, restore_export :673, `_marked` :750,
  `_payload_from_deck` :765 (today :870), `_record` :879; studio `_unshaded_notices` :388, `RESTORED_SHADING` :441,
  `restored_shading` :448, `_restored_notices` :463, `timeline_model` :476, `page_model` :690.
## STEP 2 probes (probe/route.py; clock 2026-09-01; the committed twin through the REAL upload door, real Java 21)
  `cd T && PYTHONPATH=T/src:T/tests:T/tests/lodestar python -u $B/scratch/DD-A2/probe/route.py T pristine`
  - A1 HOLDS on T: `T1 twin.mpp upload: schedule.status_date= 2025-02-07 17:00:00` (converter line: db634566, CONV's pin).
  - A2 HOLDS on T: `T3 timeline pptx rec.today= None | list keys: [derived, extras, include, lane, layout, left_out, rows,
    sheet, source, values] | status_date … ABSENT`; `R1 timeline restore pptx|pdf|xlsx: dataDate= 2026-09-01`.
  - Compare: `C1 prior.sd= 2025-02-07 17:00:00 current.sd= 2025-03-10 17:00:00`; `C2 api compare: dataDate= 2026-09-01`.
  - Title keys today: [derived, links, marking, page, program, sources, title, today, window] (no `status`).
  - Pre-existing orphan legend still there (L8 backlog): `DataDate shapes: [] … legend: ['Legend text: Data date (9/1/26)']`.
## STEP 4 prototype (built before 16:01Z — time corrected from date -u; an earlier draft said 16:35Z from estimate) — `$B/scratch/DD-A2/proto` = cp of T (00_REFERENCE_INTAKE symlinked), v2 §2 built from its words
  EXCEPT where a RULING overrides v2's default: L1 as RULED by R-88 (record: the DRAWN slot's status date only, nothing typed;
  env DDA2_L1=v2 restores v2's every-derived-list wording for the LAW 1 measurement). The reader uses session_payload `_iso`
  (R-94's shape-first rule — v2 §2 says only "an ISO date": AMENDMENT). Words prototyped: W1, W2, W3 (scrubber only), W4,
  W6, W7, W8, studio_state dataDateBasis/dataDateDefault. NOT prototyped: W9 launch tile, W10 help/tour, JS palette/tour.
  Import trap on proto proved: `.../scratch/DD-A2/proto/src/schedule_forensics/__init__.py`.
  route.py on proto: `T1 … doc status_date 2025-02-07 | dataDate= 2025-02-07 basis= status`; `T2 words: the data date is
  2025-02-07 (the file's status date)`; `T3 … status_date: {'list': '2025-02-07'} | Data date shapes present | Title keys + status
  | subtitle 'Prepared 2026-09-01 · data date 2025-02-07 · …'`; `R1 restore pptx|pdf|xlsx: dataDate= 2025-02-07`;
  `C2 api compare: dataDate= 2025-03-10 | api timeline: 2025-02-07` (two dates live, L4); `C3 … {'current': '2025-03-10',
  'prior': 'ABSENT'}` (L1 ruled: no PRIOR leak).
  wit.py on proto (clock 2026-09-01, golden LTF 2025-02-07 / LTF2 2025-03-10):
  - T4 `compare default ('2025-03-10','status')`; `swap ('2025-02-07') msg … now the CURRENT schedule's status date, 2025-02-07.`;
    W6 notice after swap: True; typed then swap `('2025-01-15','chosen')`; clear `('2025-02-07','status')` + W4 words;
    mixed (CURRENT Excel) `('2026-09-01','clock')`.
  - REC compare nothing typed `{'current': '2025-03-10', 'prior': '-'} | Title {'current': '2025-03-10'}`; typed `today=2025-01-15
    | {'current': '-', 'prior': '-'} | Title status: -`.
  - T5s Compare restore pptx|pdf|xlsx `('2025-03-10','status')`, W8 words, THEN SWAP -> `('2026-09-01','clock')` with swap msg
    exactly "Prior and current swapped." — L1's cost BITES SILENTLY in the swap message (see FINDINGS F2).
  - T11 Title default `{'list': '2025-02-07'}`, typed `-`; T10 default-norecord restore `('2025-02-07','status') doc.status_date
    2025-02-07` (L2 holds); typed restore then clear -> `('2026-09-01','clock')` "…drawn at the computer's date." (L1 cost).
  - Excel list timeline `('2026-09-01','clock','clock')` (today's).
- T6 (probe/t6.py; item written by build_payload on proto from golden LTF; read by schedule_from_record) on 3.13.18 AND
  3.10.20 (reports/ only; the web package needs uvicorn on 3.10 so the item is made on 3.13): IDENTICAL on both —
  '2025-02-07'->2025-02-07, None/absent->None; '20250207', '2025-W06-5', '2025-02-30', ' 2025-02-07', 20250207, ['…'],
  '2025-02-07T17:00:00' -> REFUSED "the record's list schedule carries a status date that is not a date"; '9999-12-31' and
  '1984-01-01' ACCEPTED (no bound: see lane R overlap). NOTE: `python -I` ignores PYTHONPATH — a first run with -I imported
  MAIN's installed package and failed (ModuleNotFound schedule_read): never use -I with a PYTHONPATH tree.
- PREVIEW (probe/prev.py): pristine `held LTF timeline window proposal: 2026-09-01`; proto `2025-02-07`; proposal today
  2025-03-01 both; examples on empty pages 2026-09-01 both. v2's `_preview` rule HOLDS as built.
- N3 class on T (probe/n3.py): a TYPED data date 9999-12-31 / 9999-06-01 / 9998-01-01 / 2149-12-31 with NO window -> 303 then
  200 on /onepager, /api/state, pptx, pdf, xlsx, /launch (no crash on T). A lone far data date does not reach N3 here.
## LANE OVERLAPS (read from $B/lanep/P-v2-on-ba09ff5.patch and $B/lanes/R-design/R-proto-v1.patch — both in flight)
- LANE R adds `reports/onepager.drawn()` (0002-01-01..9998-12-31) and applies it to "a list's cell, the date window, the data
  date, a record, a schedule" — DD's new record key `status_date` and the schedule's StatusDate are NEW data-date entries the
  bound must cover (proto accepts '9999-12-31' in the record). Same FILE, adjacent hunks: R edits set_today :377-388 (DD W4
  edits the clear branch :376), document() :251 (DD adds status_date= after :254), page_model :692-694 (DD's W6 notice),
  session_payload restore_payload :1290 data-date check (DD W8 edits the same block), `_iso`-adjacent `_positional`.
- LANE P edits lodestar_studio.js :798 (the palette line right above DD W3's "Use the computer's date" :800 — adjacent ->
  a three-way merge conflict is likely), lodestar_launch.py :158/:216 (DD W9 tile at :119-130), server.py :201 STATIC_ASSETS,
  lodestar_studio.py :2059 `_export_section`.
## 3(a) CENSUS (probe/census.py on PRISTINE T, finished ~16:03Z; output scratch/DD-A2/census.txt)
  `cd T && PYTHONPATH=T/src:T/tests:T/tests/lodestar python -u probe/census.py T pop.txt` — population: every tracked MSPDI
  (.xml / .xml.gz, 43) + every tracked .mpp (29, through the REAL upload door: the bridge + db634566) = 72; each read by the
  door, then mapped to ALL its tasks (an in-memory flag set on every task + one swimlane; the schedule itself as read), Timeline
  deck via the studio's own `page_model` and `unshaded_named` at today = the CLOCK (2026-12-12) vs today = the file's STATUS
  DATE (= the geometry v2's default gives; A6), plus the PPTX 'Done part' shapes under the clock vs the status date TYPED.
  PRINTED: `TOTAL {'files': 72, 'status': 67, 'drawn': 72, 'differ': 0}`; summed: clock drawn/shaded/named
  [28100, 8688, 274]; status-date (the 67 with one) [28052, 8688, 274]; per file the named UIDs identical; pptx Done-part
  counts identical. => THE PREMISE OF 3(a) FELL: the shading and C''s naming do NOT depend on the data date (`_shading` /
  `unshaded_why` read Stop/Start/Finish/percent/segments only; `shade_part`/`shade_shows` read the user's WINDOW, never
  `today` — read and executed). NUMBERS LINE for the build: 72 files, 8,688 shaded, 274 named, 0 differ.
  WHAT DOES MOVE: the slide COUNT K on 2 of 72 — `Hard_File.mpp` and golden `fuse_hardfile/Hard_File` K 2 (clock) -> 1 (status
  date 2026-07-07): the axis no longer widens to the clock, so the deck paginates differently (the typed-date geometry; a pin
  mover for any test that pins K of a status-bearing file under a clock, not a defect).
  A5 re-measured: status stamps 64 at 17:00, 2 at 07:00, 1 at 08:00, 5 none; NO 00:00 stamp (UNVERIFIED sub-case stands).
- HYGIENE: my T-side probes (route/census/n3/prev) wrote 183 ignored `__pycache__/*.pyc` under T/src and T/tests (git status
  clean; `git check-ignore` = ignored; 0 pyc existed before). Removed after the runs (see below). Later runs set
  PYTHONDONTWRITEBYTECODE=1.
## §5 pins on the prototype (runtests.sh proto list1.txt; logs scratch/DD-A2/runs/proto/; one pytest at a time, PYTHONDONTWRITEBYTECODE=1)
- test_onepager_deck_exports.py: `3 failed, 27 passed` — [pptx] [pdf] [xlsx] fail at `moved == F3_MOVED_NOW` (Honeycutt
  pptx f4bdbc1b… != d47557e9…; pdf fb00e502… != e6efe57d…): SINCE v2, C' (R-90 item 5) ALREADY SPLIT F3 (F3_MOVED_NOW pins
  Honeycutt's C' bytes). DD moves BOTH layers: F3_MOVED_NOW (Honeycutt) AND F3_DIGESTS (both LTF cases now carry the record
  key + Title `status`; `_part_put_back` keeps status_date via replace). Per-case `data == _old_export(...)` held (loop ran
  through). v2 §5 item 1 / L9's re-pin shape is STALE: it must now pin Honeycutt as "C' bytes + exactly the DD key" and
  Plng Pkg as "52435142 bytes + exactly the DD key" (decoded), and keep 52435142's digest over the other 33.
- test_session_payload_schedule.py: `2 failed, 92 passed` — the two v2 §5 item 2 names RED WITH THE EXCEL DOOR BUILT:
  `status_date: None != datetime.date(2026, 3, 31)` (TP1). Cause: their sessions TYPE a date (`_json` -> today=
  st.onepager_today) and R-88 L1 (ruled) writes NO status date under a typed date, so the restored doc lacks what the live
  doc holds. v2 §5 item 2 ("green UNEDITED once the Excel half is built") FELL under the RULED L1: they need a named
  re-pin (`_as_restored` drops status_date where the record carries none) or `status_date` compare=False (see L3' below).
- test_lodestar_restore_api.py 15 passed (its [xlsx] case: nothing typed -> key written and read: green, as v2 says).
- test_deck_fallback_schedule.py 28 passed (the :745 census is BLIND: its synthetic schedules carry no StatusDate — v2's
  T11 is needed, confirmed), test_record_2_2 22, test_lodestar_data_date 1, launch 5, studio_api 27, restored_shading 57.
- More proto results: converter_pin 58, schedule_words 109, schedule_actions 44 (SSI pair WATCH holds), schedule 28,
  lane_s_restore 13, lane_s_marking_doors 100, join_restore_marking 12, studio_schedule_controls 51, progress_page 83,
  schedule_card 24, review_findings 29, intake 38, bounds 12, server 197 (WATCH holds), web data_date 7 / source 61 /
  page 10 / compare_page 18 / dd_line_ledger 36 (POLARIS² unedited guards green), progress_layout 109, progress_exports 167.
- test_lodestar_lane_s_dates.py `28 failed, 11 passed`: `AttributeError: 'types.SimpleNamespace' object has no attribute
  'onepager_prior'` — MY PROTOTYPE's W8 read st.onepager_prior on a Timeline restore; lane S pins restore_payload on a MINIMAL
  session namespace (the 3.10 / 3.13 subprocess tests included). A BUILD CONSTRAINT v2 does not state: restore_payload's W8
  must read every slot with getattr(st, …, None). Re-run after the fix: below.
- test_lodestar_deck_studio.py::test_a_fitting_list_is_the_old_studio_plus_three_keys `1 failed`: 101 Excel-list / template
  cases' studio-state digests moved — the two NEW state keys v2 adds (dataDateBasis, dataDateDefault) enter every state,
  Excel lists included. A PIN v2 §5 does NOT name (its `_as_h` must drop the two keys BY NAME, a lead note) — confirmed below.
- (~16:18-16:25Z) schedule_page 539 passed (WATCH holds); deck_layout 23; pptx_roundtrip 73.
- F-7 fixed in proto (getattr in W8): lane_s_dates `39 passed`. F-4 confirmed: deck_studio's test with DDA2_NOKEYS=1
  `1 passed`. F-2 confirmed as the RULED L1's doing: session_payload_schedule with DDA2_L1=v2 `94 passed`.
- CONTROL on pristine T: deck_exports `30 passed`, session_payload_schedule `94 passed`, lane_s_dates `39 passed`,
  deck_studio's test `1 passed`; T git status: 0 lines.
- T3 rewritten (probe/t3.py): proto `slide1 equal after normalising Title today/status: True`, record equal True; T `False`
  (red first).
- Patch regenerated with the F-7 fix: $B/dd/DD-v2-on-ba09ff5.patch (427 lines; `git apply --check` clean on ba09ff5 src).
- ATTACK doc: $B/dd/ATTACK-DD2.md. DONE ~16:27Z. NOT RUN: browser files, pyz, py310, LibreOffice interop, A10 executed,
  W9/W10/JS, Compare-unmapped L7, mutants of the prototype, the operator's file.
