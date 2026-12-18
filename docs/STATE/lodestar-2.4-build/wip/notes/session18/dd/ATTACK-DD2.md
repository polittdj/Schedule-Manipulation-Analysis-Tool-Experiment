# ATTACK-DD2 — DESIGN-DD-v2 re-attacked on today's #738 (ba09ff5), QC-3

Attacker: DD-A2, session 18 (lead A184), 2026-12-12, Opus 5.5 (every agent is Opus 5.5; Fable spent until
2026-12-17 05:00Z). Tree under attack: `$B/wt/DD` at ba09ff5 (read only; `git status` clean before and after).
v2 was measured on c664873d. Prototype: `$B/scratch/DD-A2/proto` (a copy of T; `00_REFERENCE_INTAKE` symlinked),
saved as `$B/dd/DD-v2-on-ba09ff5.patch` (applies clean to ba09ff5: `git apply --check`). Every printed line below
has its command and context in `$B/notes/DD-A2.md`. The probes are in `$B/scratch/DD-A2/probe/` (they do not
outlive this container; the notes hold the numbers).

The prototype builds v2 §2 from its words, with ONE departure: **R-88 L1 as the lead RULED it** (the record carries
only the DRAWN slot's status date, and only while nothing is typed). v2 §2 was written for L1 = YES. The switch
`DDA2_L1=v2` restores v2's every-derived-list wording. The reader uses `session_payload._iso` (R-94). Words built:
W1, W2, W3 (scrubber only), W4, W6, W7, W8 and the two state keys. NOT built: W9 (launch tile), W10 (help card /
tour) and the JS palette / tour.

-----------------------------------------------------------------------------------------------------
## 1. Seams re-anchored by name (T = ba09ff5)

`git log c664873d..HEAD -- src/` lists 7 commits: lanes S+X, C', the main merge, CONV, JOIN and RS.

- **Unchanged since v2:** `onepager_actions.py`, `onepager_common.py`, `onepager.py`, `onepager_compare.py`,
  `lodestar_studio.js`, `lodestar_launch.py`, `reports/onepager.py`, `reports/onepager_compare.py`, `pptx.py`,
  `lodestar_history.py`.
- **Moved:** `lodestar_schedule.py` (C': `unshaded_why` / `_shading`; the body of `document()` is unchanged),
  `session_payload.py`, `server.py`, `lodestar_studio.py` and `lodestar_actions.py`. What changed in each:
  - `session_payload.py`, lane S:
    - E-14-F1: everything is judged before the session is touched;
    - R-94: `_iso` checks the shape first;
    - R-105: `KEPT_CUI`;
    - R-103: a record with no marking is read as CUI;
    - the restore sentence's `applied` list was rebuilt.
  - `server.py`: lane S's `_may_get` and lane X's xlsx marking. `_dates` is UNCHANGED.
  - `lodestar_studio.py`: C' `_unshaded_notices`, RS `_restored_notices` / `restored_shading`, and lane X's tour.
  - `lodestar_actions.py`: the restore sentence goes to the landed page's banner.
- **New line numbers:**
  - `server.py`: `_dates` :657; the clock :662 (the only LODESTAR clock — A4 HOLDS by grep); `_studio` :846;
    `_preview` :882; `_get` :944.
  - `document` :193; `OnePagerDoc` :576.
  - `session_payload.py`: `_list_record` :260, `build_payload` :359, `schedule_from_record` :513, `_iso` :617,
    `_schedule_settings` :937, `_schedule_from_sheets` :1073, `restore_payload` :1199.
  - `onepager_actions.py`: `set_today` :368, `swap_compare` :456, `_payload_from_deck` :765, `_record` :879.
  - `lodestar_studio.py`: `page_model` :690.

-----------------------------------------------------------------------------------------------------
## 2. v2's premises and rulings, re-judged

| # | premise / ruling | printed line (this attack) | verdict |
|---|---|---|---|
| A1 | the reader's `status_date` is the file's | `T1 twin.mpp upload: schedule.status_date= 2025-02-07 17:00:00` (the twin through the real door, converter db634566) | SURVIVED |
| A2 | today's record cannot carry a status date | `rec.today= None … status_date ABSENT`; `R1 restore pptx\|pdf\|xlsx: dataDate= 2026-09-01` | SURVIVED |
| A3 | POLARIS² never holds a status date | `status_date=` is set only in `lodestar_schedule.document` and `schedule_from_record` (the prototype); the POLARIS² guards are green and unedited (data_date 7, source 61, page 10, compare_page 18, dd_line_ledger 36, record_2_2 22) | SURVIVED (T8's AST census is still owed) |
| A4 | one clock (`server.py:662`) | grep finds only `server.py:662`; `web/state.py:1435` and `app.py:1496` are POLARIS²'s | SURVIVED |
| A5 | the date part of the stamp | 64 stamps at 17:00, 2 at 07:00, 1 at 08:00, 5 files with none, **no 00:00 stamp** (census, 72 files) | SURVIVED; the 00:00 sub-case stays UNVERIFIED |
| A6 | typed geometry = default geometry | the census: per file, the PPTX Done-part shapes under the status date TYPED = under the status-date default. The rewritten T3 was not run separately (§6) | SURVIVED in substance |
| A7 | "most recent" = the CURRENT role | the operator's word | UNDECIDED (unchanged) |
| A8 | MS Project's fallback | needs MS Project | UNDECIDED (unchanged) |
| A9 | a defaulted field moves no Excel-list byte or repr | L3: `repr equal: True \| status in repr: False`; record_2_2 22 passed; test_deck_fallback_schedule.py 28 passed | SURVIVED for records and reprs. **FELL for the studio state** (F-4) |
| A10 | format 4 needs no bump | the new key is ignored by T's reader (proto decks restore on T at the clock: read, not re-run — §6) | SURVIVED by reading |
| A11 / L9 | only the two LTF F3 cases move; split re-pin | `3 failed, 27 passed`; failure at `moved == F3_MOVED_NOW` (Honeycutt pptx `f4bdbc1b…` != `d47557e9…`) | **FELL as written** (F-3) |
| A12 / L2 | the Title carries the drawn status date | `T10 restore default-norecord: ('2025-02-07','status') doc.status_date 2025-02-07`; Title `{'list': '2025-02-07'}`, typed `-` | SURVIVED |
| A13 / L4 | two dates can be live at once | `C2 api compare: dataDate= 2025-03-10 \| api timeline: 2025-02-07` | SURVIVED (forced by the rule) |
| L1 (ruled NO) | the record carries only the drawn date | `REC compare: {'current': '2025-03-10', 'prior': '-'}`; typed: `{'current': '-', 'prior': '-'}` | BUILDABLE. **Its "say so where it bites" FELL in v2's words** (F-1) |
| L3 | `repr=False` | as A9 | SURVIVED. A question added: compare=False (F-2) |
| L5 / W6 | the reversed-roles notice | `W6 notice after swap (current earlier): True` | SURVIVED |
| L6 | no new slide words | the subtitle reads `Prepared 2026-09-01 · data date 2025-02-07 · …` (an existing rule) | SURVIVED |
| L7 | an unmapped CURRENT sets the date | `T1 unmapped api: dataDate= 2025-02-07 basis= status` (Timeline); Compare-unmapped not run | SURVIVED (Timeline) |
| L8 | the orphan legend goes to the backlog | still on T: `DataDate shapes: [] … 'Legend text: Data date (9/1/26)'` | SURVIVED (still backlog) |
| L10 | DD-a then DD-b in one worktree | still true, plus NEW overlaps with lanes R and P (§4) | SURVIVED, with new overlaps |
| §2 `_preview` | the date is computed after the example and the proposal | `held LTF timeline window proposal`: pristine `2026-09-01`, proto `2025-02-07` | SURVIVED |
| §2 reader | "an ISO date gives that date" | with `_iso`, on 3.13.18 and 3.10.20 alike: `'20250207'`, `'2025-W06-5'`, `'2025-02-30'`, `' 2025-02-07'`, `20250207` and `'…T17:00:00'` are REFUSED; null and absent give None | SURVIVED only with R-94's `_iso` named (F-5) |

-----------------------------------------------------------------------------------------------------
## 3. The new interactions since v2

**(a) C' / RS shading under a status-date default.** THE BRIEF'S PREMISE FELL.

- The census covered 72 committed schedules: 43 MSPDI files, plus 29 `.mpp` files through the real upload door.
  Each one was mapped to every task, and its Timeline was built by the studio's own `page_model` /
  `unshaded_named` twice: with today = the clock (2026-12-12) and with today = the status date.
- Result: `TOTAL {'files': 72, 'status': 67, 'drawn': 72, 'differ': 0}`.
- Summed shaded / C'-named bars: **8,688 / 274 under both dates.** The named UIDs are identical file by file, and so
  are the PPTX Done-part counts.
- Why: `_shading` and `unshaded_why` read only Stop / Start / Finish / percent / segments, and `shade_part` /
  `shade_shows` read the user's window, never `today`.
- **NUMBERS LINE for the build: 72 files, 8,688 shaded, 274 named, 0 differ.**
- What DOES move: the slide count K, on 2 of 72 files: `Hard_File.mpp` and golden `fuse_hardfile/Hard_File` go
  from K 2 (clock) to K 1 (status 2026-07-07), because the axis no longer widens to the clock. This is a pin mover,
  not a defect.

**(b) RS's sentence after a restore.** NO INTERACTION.

- `restored_shading` reads `schedule`, `schedule_digest` and done parts. The new field takes no part in it.
- `test_lodestar_restored_shading.py`: 57 passed on the prototype.

**(c) Lane S's restore rules.** DD adds NO restore door. It reads one more key in the existing doors (the record,
the Excel settings, the Title).

- The marking rule (R-105, R-103) is untouched.
- **BUT the W8 literal "Marking CUI applied to both pages" contradicts lane S's sentence** (F-6).
- Lane S pins `restore_payload` on a MINIMAL session namespace (F-7).

**(d) CONV's card.** `_read_with` / `card_line` / `slot_line` show no date. NOTHING to change.

-----------------------------------------------------------------------------------------------------
## 4. Overlaps with the lanes in flight

Read from `$B/lanes/R-design/R-proto-v1.patch` and `$B/lanep/P-v2-on-ba09ff5.patch`.

**LANE R (N3):**

- Lane R adds `reports/onepager.drawn()` (0002-01-01 … 9998-12-31) for "a list's cell, the date window, the data
  date, a record, a schedule".
- DD's record key `status_date` and the schedule's StatusDate are NEW data-date entries that this bound must cover.
  The prototype ACCEPTS `'9999-12-31'` and `'1984-01-01'` in the record.
- A lone far date does NOT crash T: a typed 9999-12-31, 9999-06-01, 9998-01-01 or 2149-12-31 with no window gives
  200 on all six routes.
- The same functions are edited in adjacent hunks, so a three-way merge is likely to conflict:
  - `set_today` (R :377-388; DD W4 :376);
  - `document()` (R :251; DD after :254);
  - `page_model` (R :692-694; DD W6);
  - `restore_payload`'s data-date block (R :1290; DD W8).

**LANE P:**

- `lodestar_studio.js` :798 (the palette line right above DD W3's :800 — adjacent);
- `lodestar_launch.py` :158 / :216 (DD W9 :119-130);
- `server.py` :201;
- `lodestar_studio.py` `_export_section` :2059.

-----------------------------------------------------------------------------------------------------
## 5. FINDINGS (each against v2 as written)

**F-1 (LAW 2 words; FELL): v2's words cannot say where the ruled L1 bites, so it bites silently.**

- A Compare restore (pptx / pdf / xlsx) gives `('2025-03-10','status')`. Then **Swap gives `('2026-09-01','clock')`,
  and the swap message is exactly "Prior and current swapped."** W7 can only say "…now the CURRENT schedule's status
  date, X".
- A typed deck restored and then cleared gives the clock, with today's words.
- R-88 L1 requires the page to SAY so where L1 bites.
- v2 §3 T5s ("Compare restore then Swap gives the PRIOR's date"; "clearing a typed date after a restore returns to
  the file's date") is FALSE under the ruled L1. Measured: clock, both times.
- v3 needs words for "the restored file does not carry this schedule's status date". The page cannot tell "the file
  had none" from "it was not recorded".

**F-2 (pins): two v2 §5 item 2 witnesses stay RED with the Excel door built.**

- `test_session_payload_schedule.py::test_a_values_row_is_eleven_cells_where_its_last_extra_is_blank` and
  `…[Hard_File_updated, 138]` print `status_date: None != datetime.date(2026, 3, 31)`.
- Their sessions TYPE a date, so the ruled L1 writes no key.
- v3 must choose:
  - re-pin `_as_restored` to drop `status_date` where the record carries none (named; a lead note); or
  - make the field `compare=False` (ask: it would then also take no part in `==` anywhere — measure before ruling).

**F-3 (pins): F3 is no longer the v2 picture.**

- C' already split F3 (`F3_MOVED` / `F3_MOVED_NOW`: Honeycutt, task 3948).
- DD moves BOTH layers: Honeycutt's `F3_MOVED_NOW`, and the `F3_DIGESTS` over both LTF cases (record key + Title
  `status`; `_part_put_back` keeps the field).
- Re-pin shape for v3:
  - Plng Pkg = 52435142 bytes + exactly the DD key;
  - Honeycutt = the C' bytes + exactly the DD key (decoded);
  - 52435142's digest stays over the other 33.

**F-4 (pins, NOT in v2 §5):** `test_lodestar_deck_studio.py::test_a_fitting_list_is_the_old_studio_plus_three_keys`
goes RED on 101 Excel / template cases. The two new state keys (`dataDateBasis`, `dataDateDefault`) enter every
studio state. `_as_h` must drop them BY NAME.

**F-5 (spec):** the record reader must be R-94's `_iso` (shape first). A `fromisoformat` reader accepts `'20250207'`
on 3.13 only. A mutant is owed.

**F-6 (TEXT):** W8's literal hard-codes "Marking CUI applied". Lane S's restore sentence now composes `applied`
(data date, marking) plus `KEPT_CUI`. W8 must replace only the data-date part and keep lane S's marking part. The
prototype does so: `No data date was set in the export: each page draws its schedule's status date (this page
2025-02-07), or the computer's date. Marking CUI applied to both pages.`

**F-7 (build constraint):**

- `restore_payload` runs on lane S's minimal `SimpleNamespace` sessions.
- On the prototype `test_lodestar_lane_s_dates.py` went `28 failed, 11 passed`, with `AttributeError: …no attribute
  'onepager_prior'`. That was my W8 reading every slot.
- v3: read each slot with `getattr(st, …, None)`. Re-run after that fix: §6.

**F-8 (NOTE):**

- The record reader takes 1984 and 9999 dates (lane R's bound — §4).
- A status date outside the window is still "shown" by the subtitle / orphan legend. L1's "the slide shows it"
  leans on the orphan legend that L8 backlogs when made == the status date.

-----------------------------------------------------------------------------------------------------
## 6. Pins on the prototype, and what was not run

Test files on the prototype (one pytest at a time):

- **GREEN:**
  - `test_lodestar_restore_api.py` 15;
  - `test_deck_fallback_schedule.py` 28 (the :745 census is BLIND: no synthetic schedule carries a StatusDate, so
    v2's T11 is needed);
  - `test_record_2_2.py` 22;
  - `test_lodestar_data_date.py` 1, `test_lodestar_launch.py` 5, `test_lodestar_studio_api.py` 27;
  - `test_lodestar_restored_shading.py` 57, `test_lodestar_stopped_tasks.py` 22,
    `test_lodestar_converter_pin.py` 58;
  - `test_lodestar_schedule_words.py` 109, `test_lodestar_schedule_actions.py` 44, `test_lodestar_schedule.py` 28;
  - `test_lodestar_lane_s_restore.py` 13, `test_lodestar_lane_s_marking_doors.py` 100,
    `test_lodestar_join_restore_marking.py` 12;
  - `test_lodestar_studio_schedule_controls.py` 51, `test_lodestar_progress_page.py` 83,
    `test_lodestar_schedule_card.py` 24;
  - `test_lodestar_review_findings.py` 29, `test_lodestar_intake.py` 38, `test_lodestar_bounds.py` 12,
    `test_lodestar_server.py` 197;
  - the five POLARIS² web guards;
  - `test_onepager_progress_layout.py` 109, `test_onepager_progress_exports.py` 167,
    `test_onepager_deck_layout.py` 23, `test_pptx_roundtrip.py` 73.
  - `test_lodestar_schedule_page.py` 539 (the largest-pair bound WATCH holds).
- **RED:** F3 (F-3), session_payload_schedule × 2 (F-2), deck_studio × 1 (F-4), lane_s_dates (F-7, the prototype's
  own defect).
- **Each red's cause, confirmed:**
  - lane_s_dates after the F-7 fix: `39 passed`;
  - deck_studio's test with `DDA2_NOKEYS=1`: `1 passed`;
  - session_payload_schedule with `DDA2_L1=v2`: `94 passed`. So F-2 is caused by the RULED L1, not by the Excel
    door.
- **CONTROL on pristine T (each green):** deck_exports 30, session_payload_schedule 94, lane_s_dates 39, deck_studio's
  test 1.
- **Rewritten T3** (probe/t3.py: default deck vs the same date typed): proto `differ ['ppt/slides/slide1.xml',
  'customXml/item1.xml'] | slide1 equal after normalising Title today/status: True | record equal …: True`. On T the
  slide1 comparison prints `False` (no line): RED-FIRST holds.
- **NOT RUN (UNVERIFIED):**
  - every `*_browser.py`, `test_lodestar_pyz.py` (moves by construction) and `test_lodestar_py310.py`;
  - `test_pptx_libreoffice_interop.py`;
  - A10 executed (T's reader on a proto deck);
  - W9 / W10 / JS;
  - the Compare-unmapped L7 case;
  - mutants of the prototype;
  - the operator's own file (not in this container).
