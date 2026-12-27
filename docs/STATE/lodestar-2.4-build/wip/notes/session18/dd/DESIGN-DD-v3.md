# DESIGN-DD-v3: the data date starts at the schedule's status date (R-84 (3)), third pass, folded on #738 (ba09ff5)

Folder: DD-F2, session 18 (lead A184), 2026-12-12, Opus 5.5 (every agent is Opus 5.5; Fable spent until
2026-12-17 05:00Z). Tree T = `$B/wt/DD` at ba09ff5 (read only; `git status` clean). v2 (`$B/dd/DESIGN-DD-v2.md`) was
measured on c664873d; its re-attack (`$B/dd/ATTACK-DD2.md`, DD-A2) is TESTIMONY — every line this design builds on was
re-run on my own prototype (§1b). Prototype: `$B/scratch/DD-F2/proto` (a copy of T; `00_REFERENCE_INTAKE` symlinked),
its diff `$B/dd/DD-v3.patch` (applies to ba09ff5; a DESIGN prototype, not for commit). Notes with every command:
`$B/notes/DD-F2.md`. Words marked "default words" are **the operator's to change**.

The operator (R-84 (3)): "3 yes - and if comparing files I want you to use the most recent version". The lead's reading
(R-84, R-88 L5): "most recent version" = the file in the CURRENT role; Swap moves it. A NUMBERS line (LAW 2): the
data-date line, its legend entry, the subtitle's "data date X" and the takeaway's words are read as facts.

------------------------------------------------------------------------------------------------------------------
## 0. The rule in ten lines

1. `OnePagerDoc.status_date` (LAST field, `None` default, `repr=False`, compares) = the schedule's StatusDate, its
   calendar date (never +1), set ONLY in `lodestar_schedule.document` and `session_payload.schedule_from_record`.
2. A page's data date = the analyst's typed date, else the status date of the document THAT PAGE DRAWS (Timeline: its
   list; Compare: CURRENT), else the computer's date. One typed setting for both pages; a per-page default (R-88 L4).
3. The basis has FOUR values: `chosen`, `status`, `clock`, and NEW `unrecorded` — the computer's date over a RESTORED
   schedule list whose export did not record a status date (the price of R-88 L1, now said where it bites: F-1).
4. The record carries `status_date` ONLY for the drawn slot, ONLY while nothing is typed, ONLY on a derived list
   (R-88 L1 as RULED). The Title's `status` key is copied FROM that record key (one source; R-88 L2).
5. The record's key is read by R-94's `_iso` (yyyy-mm-dd, shape first) or refused by name; `null` / absent = None.
6. Words: takeaway brackets (W1, W2, W1u), clear (W4, W4u), Swap (W7, W7u, W7c), restore (W8), launch tile (W9),
   help card + palette + tour (W10, W3). The slide gets NO new words (R-88 L6).
7. An Excel list, POLARIS² and every session without a status-bearing document: byte-identical (the studio state
   gains a key ONLY while the page's document carries a status date — F-4 folded away, no pin moves).

------------------------------------------------------------------------------------------------------------------
## 1. What fell in ATTACK-DD2, and how v3 changes

### 1a. Each finding against v2, re-run on MY prototype

| ATTACK-DD2 | what v2 said | v3 (and the line that shows it, re-run on MY prototype) |
|---|---|---|
| 3 (a) premise FELL: the data date moves no shading / naming | v2 did not measure it; the brief asked for the census | KEPT as a NUMBERS LINE the build must hold (§4); re-run on the v3 seam itself (`data_date`, not a typed date) |
| F-1 the ruled L1 bites SILENTLY (Swap after a Compare restore -> clock, "Prior and current swapped.") | W7 only for a status date; T5s expected the PRIOR's date | NEW basis `unrecorded` + W1u / W4u / W7u / W7c (§3). `wit.py` on v3: Compare restore pptx / pdf / xlsx -> `2025-03-10`; Swap -> `2026-09-01` with "Prior and current swapped. The data date is now the computer's date: the restored file does not record the CURRENT schedule's status date. Load the schedule itself to use it."; typed restore + clear -> clock with W4u. v2's T5s expectations are REPLACED by these (§6 W-F1a/b) |
| F-2 two v2 §5 item 2 witnesses stay red (their sessions TYPE a date) | "green UNEDITED once the Excel door is built" | RE-PIN BY NAME (§8 P2): `_as_restored(doc, *, typed=False)`; the two tests pass `typed=True` and gain POSITIVE asserts (the record carries no key; the restored date is None). Not `compare=False` (§10 Q2, measured) |
| F-3 F3 already split by C'; DD moves F3_MOVED_NOW AND F3_DIGESTS | "pin the LTF pair anew" | NO CONSTANT CHANGES (§8 P1): `F3_STATUS` names the two LTF cases; their export is checked DECODED to add exactly the drawn status date (`_dd_delta`), then the status date is taken away and the old path runs unchanged (C' put-back, F3_MOVED_NOW, F3_DIGESTS) |
| F-4 `test_a_fitting_list_is_the_old_studio_plus_three_keys` red on 101 cases (two new state keys) | two unconditional keys `dataDateBasis`, `dataDateDefault` | ONE key `dataDateStatus` (the page's status date, ISO), present ONLY while the page's document carries one: an Excel list's state is byte-identical. Measured: deck_studio `13 passed` on v3 src, UNEDITED |
| F-5 the reader must be R-94's `_iso` | "an ISO date gives that date" | `_iso` named (§2); witness T6 (six bad shapes refused by name); mutant M8 |
| F-6 W8's literal collided with lane S's KEPT_CUI | "Marking CUI applied" hard-coded | W8 replaces ONLY the data-date part; lane S's `applied` / `KEPT_CUI` composition kept; witness W-F6 restores an Unclassified status export into a CUI session and into an Unclassified one |
| F-7 `restore_payload` on lane S's minimal sessions | slots read directly | every slot by `getattr(st, …, None)` (§2); lane_s_dates 39 passed on v3 src |
| F-8 the record reader takes 1984 / 9999 | — | lane R's DESIGN-R §7 MEASURED that the data date needs no bound (it widens the axis only within ~6 months of drawn data); DD adds none; lane R's `can_draw` stays at the doors where data ENTERS. A status date outside the window draws no line (the existing note) |
| overlaps (lane R, lane P) | — | §5: lane R serializes R3 / R4 AFTER DD (its own §9); lane P's JS :798 sits beside DD's :800 (a three-way merge for the lead) |
| (v3's own) Title `status` built from the drawn doc | v2: from `st` | COPIED from the record's own key: the Title cannot name a date the record does not (mutant M7) |
| (v3's own) W10 "Leave it blank for the computer's date." | v2 named a help card :2654 | the sentence is the studio TOUR's `datadate` entry (lodestar_studio.py :2766 on T); FALSE under DD, so corrected in DD-b (R-97), plus `lodestar/README.md` :14 / :95 |

### 1b. Premises v3 builds on, re-run by DD-F2 (printed lines; commands in the notes)

| # | premise (v2 / ATTACK-DD2) | printed line, re-run by DD-F2 on the v3 prototype or a pristine copy of T | status |
|---|---|---|---|
| A1 | the reader's `status_date` is the file's own (the twin through the real door) | census: `00_REFERENCE_INTAKE/mpp/Large_Test_File.mpp \| status 2025-02-07 17:00:00 \| … \| seam 2025-02-07 True` (converter db634566); T1 ×5 against ElementTree literals (green in the module's `25 passed`) | HOLDS |
| A2 | T's record cannot carry a status date | the witness module on a pristine copy of T: T2 `assert ('2026-09-01' == '2025-02-07'`, T6 `KeyError: 'status_date'` | HOLDS: the record change is needed |
| A3 | POLARIS² never holds a status date | the POLARIS² guards green UNEDITED on v3 src: web data_date 7, source 61, page 10, compare_page 18, dd_line_ledger 36, dd_line_render 4, deck_page 19, matching_notice 18, change_log_complete 12; T8 (AST) owed | HOLDS (T8 still owed) |
| A4 | one LODESTAR clock | grep on the v3 proto: `lodestar/server.py:665` only (POLARIS²'s `state.py:1435`, `app.py:1496` aside) — after folding DD-A2's second clock read in `_preview` (`made = clock = self._dates(page)[1]`) | HOLDS (v3 keeps it) |
| A5 | the stamp's date part; no 00:00 stamp | census: 64 at 17:00, 2 at 07:00, 1 at 08:00, 5 none | HOLDS; the 00:00 sub-case UNVERIFIED |
| A6 | typed geometry == default geometry | census: Done-part shapes equal under clock-typed / default / status-typed exports on 72 of 72 | HOLDS |
| A7 / A8 | the operator's word / MS Project's fallback | — | UNDECIDED (§11) |
| A9 | a defaulted field moves no Excel-list byte, repr or state | G2 green on T and v3; record_2_2 22, fallback 28, deck_studio 13 green UNEDITED; P3 (NEW_DOC) | HOLDS — F-4 folded away |
| A10 | format 4 needs no bump | by reading (T's reader ignores an unknown list key) | HOLDS by reading only |
| A13 / L4 | two dates live at once | T4: Compare `2025-03-10` while the Timeline is at `2026-09-01` | HOLDS |
| L1 (ruled) | the record carries only the drawn date | T4r: record `{'current': '2025-03-10'}`, PRIOR's date in no byte of the PDF / XLSX; typed: no key | HOLDS; its cost now SAID (F-1) |
| L2 | the Title restores the drawn date | T10: a record-less deck restores `2025-02-07` | HOLDS |
| L5 / W6 | the reversed-roles notice | T4: "is earlier than the PRIOR's" after Swap | HOLDS |
| L7 | an unmapped schedule's document carries its date | T1 builds every document with `FieldMapping("", "", ())` | HOLDS (document level; the Compare-unmapped page case not run) |
| `_preview` | the date decided on the COPY after the proposal | T7p | HOLDS; M14 red |
| 3 (a) | the data date moves shading / naming | census: `'differ': 0`, 8,688 / 274 under both | FALLS (again) — a NUMBERS line (§4) |
| 3 (b) / (c) / (d) | RS; no new restore door; the card shows no date | restored_shading 57, lane S's six files (39 / 13 / 100 / 86 / 16 / 12) green on v3 src; no new door in the patch; CONV's `_read_with` / `card_line` untouched | HOLD |

------------------------------------------------------------------------------------------------------------------
## 2. THE RULE (precise enough to build from)

**The field.** `reports/onepager.py::OnePagerDoc` gains, AFTER `schedule_digest` (the last field today, :622):
`status_date: dt.date | None = field(default=None, repr=False)` — compares (R-88 L3; §10 Q2 measures why not
`compare=False`). Set in exactly two places:
- `web/lodestar_schedule.py::document` (:193): `status_date=schedule.status_date.date() if schedule.status_date is not
  None else None` — the stamp's calendar date, no time-zone arithmetic (`_parse_datetime` dropped any offset); a stamp
  before 1985 or unreadable is already None in the reader. NEVER `+1 day` (mutant M3).
- `reports/session_payload.py::schedule_from_record` (:513): the record key, read below.
`held_doc`'s `replace(doc, schedule=None)` keeps the field (undo / redo / MAX_HELD).

**The seam** (NEW, `web/onepager_common.py`, after `cached_layout` :230; every slot read with `getattr`):
- `page_doc(st, page)`: Compare's CURRENT for `page` in {"compare", "onepager-compare", "/onepager-compare"} (read as
  `lodestar_actions.page_of` reads it), else the Timeline's `onepager`.
- `page_status_date(st, page)`: `page_doc(...).status_date`, or None.
- `status_unrecorded(doc)`: `doc.derived` and `doc.status_date is None` and `doc.schedule is None` and not
  `doc.schedule_digest` — a schedule's list RESTORED from an export (record or deck shapes: the shape
  `lodestar_schedule.not_held` and RS's `restored_shading` already read) that recorded no status date. A list let go
  past MAX_HELD keeps its digest AND its status date, so it is never "unrecorded".
- `data_date(st, page, clock)`: `st.onepager_today`, else `page_status_date`, else `clock`.
- `data_date_basis(st, page, today)`: "chosen" when typed; "status" when `page_status_date == today`; "unrecorded"
  when `status_unrecorded(page_doc)`; else "clock". It never claims "status" for a date that is not the status date.
- `basis_words(basis, compare)`: the takeaway's bracket; "" keeps today's words (W1, W2, W1u below).

**Where it is decided** — `lodestar/server.py`:
- `_dates(self, page="timeline")` (:657) returns `(data_date(st, page, clock), clock)`; the clock stays the one clock
  `self.server.today or dt.date.today()` (A4).
- `_studio(page)` (:846): its page. `_get` (:944): `/onepager` and `/export/*/onepager*` (not `-compare`) -> "timeline";
  `/onepager-compare` and `/export/*/onepager-compare` -> "compare"; `/api/state` -> its query (through `_studio`);
  `/launch` -> both loaded pages (W9). `/export/*/onepager-template` uses no date.
- `_preview(page, raw)` (:882): the date is computed on the COPY, AFTER the example is put on it and after a proposed
  `today` is applied (today it is computed at the top, from the session) — mutant M14.
- POLARIS²'s `web/app.py::_onepager_dates` is NOT edited (A3).

**The cases** (v2 §2's table, with what fell corrected):

| case | data date | takeaway bracket (default words) |
|---|---|---|
| Timeline, one schedule with a status date, nothing typed | its status date | "(the file's status date)" (W1) |
| a schedule with NO status date (absent, unreadable, pre-1985) | the computer's date | "(the computer's date)": today's bytes |
| Compare, nothing typed | CURRENT's status date (A7) | "(the CURRENT schedule's status date)" (W2) |
| Compare, CURRENT an Excel list / no status date | the computer's date | today's bytes |
| Compare, CURRENT loaded, not yet mapped | CURRENT's status date (L7) | W2 |
| Compare, CURRENT's status date EARLIER than PRIOR's | CURRENT's | W2 + studio notice W6 (never on the slide) |
| Swap, nothing typed, the start date moved | the new CURRENT's | Swap message W7 / W7u / W7c |
| the analyst types a date | that date, both pages, every new load (W5, ADR-0541) | "(set with the Data date control)": today's bytes |
| the analyst clears it | each page its own default | clear message W4 / W4u |
| a restored record, nothing typed in it | each restored derived list's recorded status date (drawn slot only) | W8 in the restore sentence |
| a restored record / deck that recorded NO status date for the drawn list (typed export; old record; PRIOR after Swap) | the computer's date | "(the computer's date: the restored file does not record this schedule's status date)" (W1u) |
| a deck that lost its record (rebuilt from shapes) | not typed: the Title's `status` on the slot the slide drew (L2) | as above |
| preview (scrubber, demos) | the proposed date, else the COPY's default | as above |
| status date outside the plotted window | `plot_window`'s rule (the line drawn only within 183 days of the data; else the page note) | as above |
| an Excel list (either page); POLARIS² | the computer's date / `_onepager_dates` | today's bytes |

**The record (format 4 stays 4; A10).**
- `build_payload` (:359), after the lists are built: the DRAWN slot (`current` on Compare, `list` on the Timeline)
  gets `"status_date": "YYYY-MM-DD"` iff `today is None` (nothing typed — `today` is `st.onepager_today`, both callers
  `onepager_actions` :903 / :1336), its document has a status date, and its record is derived. NEVER the PRIOR's
  (mutant M6), never under a typed date (M5), never on an Excel list.
- `schedule_from_record` (:513): absent or `null` -> None; a str read by `_iso` (:617, R-94: shape first, then
  `date.fromisoformat`) -> the date; anything else -> `PayloadError(f"{where} carries a status date that is not a date")`
  — refused by name, never repaired (mutant M8: a `fromisoformat` reader takes "20250207" on 3.11+ only).
- `_schedule_settings` (:937) adds the row `("{slot} status date", iso)` when the key is present;
  `_schedule_from_sheets` (:1073) reads it back into the same key (mutant M12).
- The record's top-level `"today"` keeps its meaning: the CHOSEN date or `null`.
- `onepager_actions._record` (:879): the Title settings gain `"status": {slot: iso}` COPIED from the record's own key
  for the drawn slot (one source: the Title can never name a date the record does not; mutant M7).
- `_payload_from_deck` (:765) `listed()`: a marked slot named in the Title's `status` gets `out["status_date"]`,
  validated by `schedule_from_record` — the one reader.
- `restore_payload` (:1199): W8 below; every session slot read with `getattr(st, …, None)` (F-7: lane S restores onto
  MINIMAL sessions); lane S's marking part (`marking CUI` / `KEPT_CUI`) is kept as lane S composes it (F-6).

**LAW 1.** The status date is schedule content: it reaches the page's words, the loopback state JSON
(`dataDateStatus`), the launch tile, and an export ONLY where the slide itself draws that date (the drawn slot, nothing
typed — L1); never the PRIOR's (T4r, M6). No new log line; the one new refusal is fixed words with no value echoed
("… carries a status date that is not a date"). No network, nothing new on disk.

**Nothing changes for an Excel list or POLARIS².** A status date is set only at the two named sites; every new argument
of a shared function is keyword-only with a default that writes today's bytes; the studio state's new key and every
new sentence branch fire only while a document carries a status date or is `status_unrecorded` (an Excel list never is:
`derived` is empty).

------------------------------------------------------------------------------------------------------------------
## 3. The words (all DEFAULT WORDS, the operator's to change)

Every string below is built in the prototype and printed by a witness (§6) unless marked "not run". Where a sentence
names a date, it names the one the page draws.

- **W1** takeaway, Timeline: "… the data date is 2025-02-07 (the file's status date)". (`basis_words`)
- **W1u** takeaway, a restored list with no recorded status date: "… the data date is 2026-09-01 (the computer's date:
  the restored file does not record this schedule's status date)". Compare: "… the CURRENT schedule's status date".
- **W2** takeaway, Compare: "On this slide the data date is 2025-03-10 (the CURRENT schedule's status date)."
- **W3** the clear control on a page whose document has a status date: scrubber button "File's status date"
  (`_scrubber(…, model_status=True)`); palette "Use the file's status date" (JS :800 reads `S.dataDateStatus`). Else
  today's "Computer's date" / "Use the computer's date". No second button: to draw today, type it.
- **W4** clear message, the page's document has a status date: "Data date cleared — on this page the red line is drawn
  at the file's status date, 2025-02-07; each page follows its own schedule's status date, or the computer's date where
  it has none." (Compare: "the CURRENT schedule's status date"). The page has none but another page's document does:
  "Data date cleared — on this page the red line is drawn at the computer's date; each page follows its own schedule's
  status date, or the computer's date where it has none."
- **W4u** clear message, the page draws a restored list with no recorded status date: "Data date cleared — the red line
  is drawn at the computer's date: the restored file does not record this schedule's status date. Load the schedule
  itself to use it." Otherwise today's bytes ("Data date cleared — the red line is drawn at the computer's date.").
- **W5** a typed date stays when a new schedule is loaded (ADR-0541; unchanged).
- **W6** studio notice (never on the slide; heading "Status dates"): "The CURRENT schedule's status date (2025-02-07) is
  earlier than the PRIOR's (2025-03-10). The data date follows the CURRENT schedule — Swap if the roles are reversed."
- **W7** Swap, nothing typed, the start date moved, the new CURRENT has one: "Prior and current swapped. The data date
  is now the CURRENT schedule's status date, 2025-02-07."
- **W7u** … the new CURRENT is a restored list with none recorded: "Prior and current swapped. The data date is now the
  computer's date: the restored file does not record the CURRENT schedule's status date. Load the schedule itself to
  use it."
- **W7c** … the new CURRENT is a file with none, or an Excel list: "Prior and current swapped. The data date is now the
  computer's date." Typed, or the date did not move: today's "Prior and current swapped."
- **W8** restore sentence, nothing typed in the record and a document of the session carries a status date: the part
  "The computer's date and marking CUI applied to both pages." becomes "No data date was set in the export: each page
  draws its schedule's status date (this page: 2025-02-07), or the computer's date." FOLLOWED BY lane S's marking part
  exactly as lane S composes it: " Marking CUI applied to both pages." / " Marking Unclassified applied to both pages."
  / nothing, then lane S's `KEPT_CUI` sentence when a CUI session kept its marking (F-6). Otherwise today's bytes.
- **W9** launch tile (`lodestar_launch_html(…, pages=…)`, one entry per LOADED page: the Timeline when it holds a list,
  Compare when it holds a CURRENT): every loaded page starts at the same status date -> "2025-02-07 · file status
  date"; they differ (or one is at the clock) -> "Timeline 2025-02-07 · Compare 2025-03-10"; typed -> "2025-01-15 · set
  by you"; no page with a status date -> today's "2026-09-01 · computer date".
- **W10** the studio TOUR's `datadate` entry (lodestar_studio.py :2766 on T; its old last sentence "Leave it blank for
  the computer's date." turns FALSE under DD, R-97): "The red line, its caption and the legend follow the date you set
  here on both pages and in every PowerPoint. Leave it blank and each page starts at its schedule's status date — or,
  for a list or a schedule without one, the computer's date." The demo's line (JS :996) when `S.dataDateStatus`:
  "The data date is the file's status date until you set one." `lodestar/README.md` :14 ("your computer's date
  unless …") and :95 ("go back to the computer's date") are made true in the same change (not prototyped).
- **W11** THE SLIDE: no new words (R-88 L6). Subtitle "Prepared … · data date 2025-02-07 · …" and legend "Data date
  (2/7/25)", as on the operator's own typed deck.
- **State key** (`studio_state`): `dataDateStatus: "2025-02-07"` ONLY while the page's document carries a status date
  (`_status_key`); `dataDate` / `dataDateChosen` as today.

------------------------------------------------------------------------------------------------------------------
## 4. THE NUMBERS LINE the build must hold (3 (a), census)

ATTACK-DD2's 3 (a) premise ("a data date at the status date instead of the clock moves which bars are shaded and
named") FELL there and FALLS again here, re-measured independently on the v3 PROTOTYPE through the v3 SEAM itself
(`onepager_common.data_date`, nothing typed — not a typed date standing in for it):
`$B/scratch/DD-F2/probe/census_v3.py` (DD-A2's census, re-created and extended), population = DD-A2's `pop.txt`: every
tracked MSPDI (43, `.xml` / `.xml.gz`) + every tracked `.mpp` (29, through the REAL upload door, the bridge, converter
db634566) = 72; each mapped to ALL its tasks (an in-memory flag + one swimlane on the schedule as read); the Timeline
through the studio's own `page_model` / `unshaded_named` at the clock (2026-12-12) and at the seam's default; the PPTX
`Done part` shapes exported with the clock TYPED, with NOTHING typed (the default), and with the status date TYPED.

PRINTED: `TOTAL {'files': 72, 'status': 67, 'drawn': 72, 'differ': 0, 'shaded_clock': 8688, 'named_clock': 274,
'shaded_default': 8688, 'named_default': 274, 'K_moves': [('00_REFERENCE_INTAKE/mpp/Hard_File.mpp', 2, 1),
('tests/fixtures/golden/fuse_hardfile/Hard_File.mspdi.xml.gz', 2, 1)]}` — 72 of 72 lines "SAME"; the seam's default ==
the file's status date on all 67 that carry one (the clock on the other 5); status stamps 64 at 17:00, 2 at 07:00, 1 at
08:00, 5 none (no 00:00). The twin: `00_REFERENCE_INTAKE/mpp/Large_Test_File.mpp | status 2025-02-07 17:00:00 | items 2125
| clock (2125, 693, 23, 36) | default (2125, 693, 23, 36) | seam 2025-02-07 True | … SAME`.

**THE NUMBERS LINE the build must hold** (the verifier re-runs it on the built tree):
**72 files · 67 with a status date · the default data date == the file's status date on 67, the clock on 5 · 8,688 bars
shaded and 274 named by C' under BOTH the clock and the default, file by file, the same Unique IDs · Done-part shapes
equal under the three exports · the slide count K moves on exactly 2 files (`Hard_File.mpp`, golden `Hard_File`:
2 -> 1, the axis no longer widened to the clock) and on no other.**
Why it holds (read, and executed above): `_shading` / `unshaded_why` read Stop / Start / Finish / percent / segments only;
`shade_part` / `shade_shows` read the user's WINDOW, never `today`. What DD moves on the slide is the LINE, its legend
date, the subtitle's date and, through the axis, K — not the shading.

------------------------------------------------------------------------------------------------------------------
## 5. Files owned per sub-stage (BY NAME on T = ba09ff5), and the overlaps

Line numbers are T's (ba09ff5), found by name (grep). ONE worktree, DD-a then DD-b (R-88 L10 carried): both edit
`web/onepager_actions.py` and `reports/session_payload.py`'s neighbours.

**DD-a — the document and the record (NUMBERS + LAW 1).** Builder Opus high; first verifier the strongest available
(Fable is spent until 2026-12-17 05:00Z: Opus, said in the ADR); a second verifier (a NUMBERS / LAW 1 stage).
- `reports/onepager.py`: `OnePagerDoc` (:576) — the field after `schedule_digest` (:622).
- `web/lodestar_schedule.py`: `document` (:193) — one keyword argument.
- `reports/session_payload.py`: `build_payload` (:359), `schedule_from_record` (:513), `_schedule_settings` (:937),
  `_schedule_from_sheets` (:1073), `restore_payload` (:1199; W8, getattr).
- `web/onepager_actions.py`: `_record` (:879; the Title's `status` copied from the record), `_payload_from_deck`
  (:765; `listed()` reads it).
- Tests: the DD-a half of the new `tests/lodestar/test_lodestar_status_date.py` (T1, T6, T10, record-only-drawn, W-F6,
  the Excel-list guard) and the new T8 AST census (not prototyped); the re-pins P1, P2, P3 (§8).

**DD-b — the seam and the words (NUMBERS line).** Same worktree, after DD-a.
- `web/onepager_common.py`: NEW `DATA_DATE_*` (4), `page_doc`, `page_status_date`, `status_unrecorded`, `data_date`,
  `data_date_basis`, `basis_words` (after `cached_layout` :230).
- `lodestar/server.py`: `_dates` (:657), `_studio` (:846), `_preview` (:882), `_get` (:944: the route -> page, `/launch`).
- `web/onepager.py`: `today_words` (:525), `slide_sentences` (:754) — keyword-only `basis: str = ""`.
- `web/onepager_compare.py`: `slide_sentences` (:843) — keyword-only `basis`.
- `web/lodestar_studio.py`: `timeline_model` (:476), `compare_model` (:574), `page_model` (:690, W6),
  `_scrubber` (:937, keyword-only `model_status`) and `main_region` (:1640), the TOUR's `datadate` entry (:2766),
  `studio_state` (:2839) + NEW `_status_key`.
- `web/static/lodestar_studio.js`: the palette (:800) and the tour demo (:996).
- `web/lodestar_launch.py`: `lodestar_launch_html` (:119; keyword-only `pages`).
- `web/onepager_actions.py`: `set_today` (:368) + NEW `_cleared_words`; `swap_compare` (:456) + NEW `_swapped_words`.
- `lodestar/README.md` :14 and :95 (W10; R-97: a sentence the change makes false is corrected IN the change).
- Tests: the DD-b half of `test_lodestar_status_date.py` (T2, T4, F-1 a/b, Excel CURRENT, W9, W10, preview).

**Archive.** Every module above is an archive member (std-lib only, Python 3.10): `test_lodestar_pyz.py` is red until
the lead rebuilds (REBUILD NEEDED). Measured with the archive rebuilt IN A COPY: `test_lodestar_pyz.py` `36 passed`,
`test_lodestar_py310.py` `11 passed` (python3.10.20); the 10 changed modules parse and compile under 3.10.

**Overlaps (lanes in flight, read from their designs on ba09ff5):**
- LANE R (`$B/lanes/R-design/DESIGN-R.md` §9): R1 + R2 now; R3 (`lodestar_schedule.document`, `lodestar_studio.py`
  `page_model`) and R4 (`session_payload.py` record rows / `_window`, `onepager_actions.parse_window`) SERIALIZE AFTER
  DD's carry-in — R's own ruling ask Q11. R2 edits `server.py::_json_body` (a different function from DD's four).
  DD-A2's "drawn() must cover status_date" is SUPERSEDED: R's §7 measured the data date needs no bound and names its
  helper `can_draw`.
- LANE P (`$B/lanep/P-v2-on-ba09ff5.patch`): `lodestar_studio.js` :798 (the palette line right ABOVE DD's :800 —
  adjacent hunks: a three-way merge conflict is likely, the lead resolves by reading both), `lodestar_launch.py`
  :158 / :216 (DD's hunk is :119-130), `server.py` STATIC_ASSETS :201 (another function), `lodestar_studio.py`
  `_export_section` (another function).
- C' / RS (carried): `restored_shading` and `_restored_notices` are not edited; DD's `status_unrecorded` reads the same
  "no schedule, no digest" shape. `test_lodestar_restored_shading.py` 57 passed on v3 src.

------------------------------------------------------------------------------------------------------------------
## 6. Witnesses (each RED on T), oracles independent of the code under test

All in the NEW module `tests/lodestar/test_lodestar_status_date.py` (prototyped: 25 tests, in the patch). Fixed clock
2026-09-01; the committed golden MSPDI files (the twin `.mpp` through the bridge is the census's, §4). ORACLES: the file's
own `<StatusDate>` read by `xml.etree` (never the reader), its date part typed as literals beside it
(`2025-02-07` / `2025-03-10` / `2026-08-11` / `2026-03-31` / none); words written by hand. MEASURED: the module on the v3
prototype `25 passed in 52.68s`; the same module on a pristine copy of T `23 failed, 2 passed in 49.79s` — the 2 that pass
on T are the two NO-CHANGE GUARDS (marked G below), every other one is red on T.

| # | test (BY NAME) | claim | red on T with (printed) |
|---|---|---|---|
| T1 | `test_a_schedules_document_carries_its_files_status_date[…]` ×5 (LTF, LTF2, Hard_File_updated, TP1, jacked_up_1 = none) | `document(...)` (unmapped too: L7) carries the file's date part; `repr` has no `status_date` (L3) | `AttributeError: 'OnePagerDoc' object has no attribute 'status_date'` |
| T2 | `test_the_timeline_starts_at_the_files_status_date` | `/api/state` dataDate = 2025-02-07, `dataDateStatus`; takeaway W1; the PPTX record `{"list": "2025-02-07"}`, `today` null; Title `status`; the slide's legend "Data date (2/7/25)" | `assert ('2026-09-01' == '2025-02-07'` |
| T4 | `test_compare_starts_at_the_current_schedules_status_date_and_swap_follows` | Compare 2025-03-10 while the Timeline is at the clock (L4); W2; Swap -> 2025-02-07 with W7 exactly; W6 (L5); typed 2025-01-15 survives Swap with today's message; a typed export carries no key (L1) | `assert '2026-09-01' == '2025-03-10'` |
| T4r | `test_the_record_carries_only_the_drawn_slots_status_date` | the record and the Title name ONLY CURRENT's date; PRIOR's 2025-02-07 appears in no byte of the PDF or XLSX (L1, LAW 1) | `assert {} == {'current': '2025-03-10'}` |
| G1 | `test_a_compare_with_an_excel_current_starts_at_the_computers_date` | CURRENT an Excel list, PRIOR a schedule -> the clock, no key | GUARD: green on T and on v3 |
| W-F1a | `test_a_restored_compare_swapped_says_the_restored_file_does_not_record_it[pptx]` / `[pdf]` / `[xlsx]` | restore of a nothing-typed Compare export without the file: W8 names 2025-03-10; Swap -> the clock with W7u EXACTLY; the takeaway carries W1u (F-1) | `assert "each page draws its schedule's status date (this page: 2025-03-10)" in "Restored the Compare slide …` |
| W-F1b | `test_a_typed_restore_cleared_says_why_it_is_the_computers_date` | a typed deck restored, then cleared -> the clock with W4u EXACTLY; W1u on the page (F-1) | `'…puter's date.' == '…lf to use it.'` |
| T10 | `test_a_deck_without_its_record_restores_the_drawn_status_date` | a status-default deck whose custom-XML record is cut (`without_record`) restores 2025-02-07 from the Title (L2) | `AssertionError: assert '2026-09-01' == '2025-02-07'` |
| T6 | `test_a_records_status_date_is_read_only_as_yyyy_mm_dd[…]` ×6 (`20250207`, `2025-W06-5`, `2025-02-30`, `' 2025-02-07'`, `2025-02-07T17:00:00`, the int 20250207) | refused BY NAME "carries a status date that is not a date"; `null` and `2025-02-07` read (F-5, R-94) | `KeyError: 'status_date'` (no key is written on T) |
| G2 | `test_an_excel_lists_page_gains_no_status_key_and_keeps_todays_words` | an Excel list: no state key, no record key, no Title key, today's clear message byte for byte (A9, F-4) | GUARD: green on T and on v3 |
| W9 | `test_the_launch_tile_names_each_pages_date` | "2025-02-07 · file status date"; "Timeline 2025-02-07 · Compare 2025-03-10"; typed "· set by you" | `assert '2025-02-07 · file status date' in 'Launch — LODESTAR …` |
| W10 | `test_the_help_card_names_the_status_date` | the TOUR's `datadate` sentence is W10; the old "Leave it blank for the computer's date." is gone | `assert "Leave it blank and each page starts …" in '<!doctype html>…` |
| T7p | `test_a_preview_starts_at_the_status_date_and_takes_a_proposed_date` | `/api/preview`: the example (no status) -> clock; a window proposal on the held LTF -> 2025-02-07; a proposed today wins; the session untouched | `AssertionError: assert '2026-09-01' == '2025-02-07'` |
| W-F6 | `test_the_restore_sentence_keeps_lane_s_marking_words` | an Unclassified status export restored into a CUI session ends "… or the computer's date. " + `KEPT_CUI` (and the session stays CUI); into an Unclassified session "… Marking Unclassified applied to both pages." (F-6) | red on T (no W8 part) |

DESIGNED, NOT PROTOTYPED (owed by DD-a): **T8** an AST census over `src/`: a `status_date=` keyword in an
`OnePagerDoc(...)` / `replace(...)` call appears only in `web/lodestar_schedule.py::document` and
`reports/session_payload.py::schedule_from_record`; `web/app.py` imports none of the new `onepager_common` names
(A3, POLARIS² untouched); its mutant: `status_date=` added to `parse_numbered_workbook`'s document -> red BY NAME.
**T1j** (Java-gated, as R-85's rule): MPXJ `ProjectProperties.getStatusDate()` on the committed
`00_REFERENCE_INTAKE/mpp/Large_Test_File.mpp` == `document(...)` through the bridge (the census below did this through
the real upload door; a SKIP of it on CI is a finding).

------------------------------------------------------------------------------------------------------------------
## 7. Mutants (each must go red BY NAME) — measured on the v3 prototype

Each mutant is ONE change in a src-only copy of the v3 prototype (`$B/scratch/DD-F2/probe/mutants.py`, each pattern
found exactly once); the witness module run against it. ALL 18 RED BY NAME (`runs/chain2/SUMMARY.txt`):

| mutant | the change | red (count; by name) |
|---|---|---|
| M1 | `data_date` ignores the status date (`return clock`) | 8: T2, T4, W-F1a ×3, T10, W9, T7p |
| M2 | Compare's page document = the PRIOR | 6: T4, G1, W-F1a ×3, W9 |
| M3 | `+1 day` in `document`'s conversion | 20: T1 ×4 and every server witness |
| M4 | `build_payload` writes no key | 13: T2, T4r, W-F1a ×3, T10, T6 ×6, W-F6 |
| M5 | the key written under a typed date | 2: T4, W-F1b — and P2's two re-pinned tests (`2 failed, 92 passed`) |
| M6 | the PRIOR's key written too | 5: T4, T4r, W-F1a ×3 |
| M7 | the Title drops `status` | 3: T2, T4r, T10 |
| M8 | the reader uses `date.fromisoformat` (not `_iso`) | 5: T6 ×5 (`20250207`, `2025-W06-5`, `2025-02-30`, `' 2025-02-07'`, `…T17:00:00`) |
| M9 | Swap's words dropped | 4: T4, W-F1a ×3 |
| M10 | `status_unrecorded` never true | 4: W-F1a ×3, W-F1b |
| M11 | the state key on every page (Excel lists too) | 2: G1, G2 (and, by construction, F-4's pin) |
| M12 | the Excel door drops the settings row | 1: W-F1a[xlsx] |
| M13 | the takeaway's bracket always today's | 6: T2, T4, W-F1a ×3, W-F1b |
| M14 | `_preview` reads the SESSION's date, not the copy's after the proposal | 1: T7p |
| M15 | the clear message's new words dropped | 1: W-F1b |
| M16 | `_dates` ignores the page (always the Timeline's) | 5: T4, W-F1a ×3, W9 |
| M17 | the launch tile is handed no pages | 1: W9 |
| M18 | the restore sentence's W8 part dropped | 4: W-F1a ×3, W-F6 |

P1's re-pin under M4 / M7 / M12 (measured: M4 -> `[pptx]`, `[pdf]`, `[xlsx]` red at `_dd_delta` ("large-test-file-Plng Pkg"); M7 -> `[pptx]`; M12 -> `[xlsx]`) — the re-pin has teeth. EXISTING guards under the
field comparing (v3) vs `compare=False` (§10 Q2): `test_lodestar_restore_api.py` red on M4 (`3 failed`) and M12
(`1 failed`) when the field compares, BLIND to both (`15 passed`) under `compare=False`. NOT RUN: T8's mutant
(`status_date=` on an Excel list's document) — T8 is designed, not prototyped.

------------------------------------------------------------------------------------------------------------------
## 8. Pins that move, BY NAME (measured on the v3 prototype)

MEASURED: 52 test files that name a changed function, field or sentence, run UNEDITED on the v3 prototype's src, one
pytest at a time (`runs/v3src/SUMMARY.txt`; the list is `$B/scratch/DD-F2/list1.txt`). EXACTLY three files go red, six
tests (P1-P3 below); the other 49 are green as they stand (listed in the notes). A FOURTH red, P4, came from a file
outside that list, run afterwards. Each pin below was re-pinned in the
prototype and run green (`runs/chain2`), and each has a mutant that turns it red (§7).

- **P1** `tests/reports/test_onepager_deck_exports.py::test_a_fitting_deck_exports_the_old_bytes[pptx]`, `[pdf]`,
  `[xlsx]` (F-3). Red on v3 src at `moved == F3_MOVED_NOW` (the Honeycutt case's bytes now carry the record key).
  RE-PIN SHAPE (v3; R-88 L9 carried in spirit, its shape replaced — §10 Q4): **no constant changes** —
  `F3_DIGESTS` (52435142's digest over every K = 1 case) and `F3_MOVED_NOW` (C''s Honeycutt bytes) stay byte for byte.
  NEW `F3_STATUS = {"large-test-file-Plng Pkg": "2025-02-07", "large-test-file-Honeycutt": "2025-02-07"}` (the date
  typed from the file's `<StatusDate>`); for those two cases the export is checked DECODED by NEW `_dd_delta` against
  the export of the same session with its status date taken away (NEW `_status_taken_away`): pptx adds EXACTLY the
  record's `{"list": "2025-02-07"}` and the Title's `{"list": "2025-02-07"}` (every other zip member byte-equal; the
  slide XML equal outside the Title's `descr`); pdf EXACTLY one stream differs, the record, by that key; xlsx EXACTLY one
  settings row `["list status date", "2025-02-07"]`, every other sheet and row equal in order. THEN the stripped session
  runs the old path unchanged (C' put-back, `F3_MOVED_NOW`, `F3_DIGESTS`). Plus `assert {ident for ident, _k in seen} >=
  set(F3_STATUS)`. On v3: `30 passed in 41.04s`. The F3_DIGESTS printer (`q6_head_f3.py`) is not needed (nothing
  re-printed) — v2 §5's UNVERIFIED item about its location falls away.
- **P2** `tests/reports/test_session_payload_schedule.py::test_a_values_row_is_eleven_cells_where_its_last_extra_is_blank`
  and `…::test_a_numbered_settings_series_of_ten_or_more_is_read_in_number_order[Hard_File_updated, 138]` (F-2). Red on
  v3 src: `status_date: None != datetime.date(2026, 3, 31)` — their sessions TYPE a date (`_timeline` sets
  `onepager_today=TODAY`), so the RULED L1 records none. RE-PIN: the helper `_as_restored(doc, *, typed: bool = False)`
  (default: today's behaviour PLUS the status date kept — every other call site still demands it round-trips);
  the two tests pass `typed=True` and GAIN positive asserts: TP1's own `status_date == 2026-03-31` and the session is
  typed, the Excel record carries no `status_date`, the restored document's is None. On v3: `94 passed in 2.03s`.
- **P3** `tests/reports/test_onepager_schedule_model.py::test_an_excel_lists_document_and_items_are_what_they_were`
  (NEW — in neither v2 §5 nor ATTACK-DD2). Red on v3 src: the field list `[*DOC_2_4, *NEW_DOC]` lacks the new LAST field.
  RE-PIN: `NEW_DOC` gains `"status_date": None` — the test then ALSO holds that every Excel list's document carries
  None, prints as 2.4 printed (repr=False) and hashes alike. On v3: `6 passed`; the re-pinned test on a pristine copy of T: `1 failed` (red on T).
- **NOT MOVED, measured green unedited** (v2 / ATTACK-DD2 named them as movers or watches):
  `tests/lodestar/test_lodestar_deck_studio.py::test_a_fitting_list_is_the_old_studio_plus_three_keys` (F-4 folded away:
  `13 passed`); `tests/lodestar/test_lodestar_restore_api.py` `[xlsx]` (`15 passed`); `tests/reports/test_deck_fallback_schedule.py`
  (`28 passed` — its :745 census is still BLIND to `status` because no synthetic schedule there carries a status date;
  v3's T10 / T2 read the Title on a status-bearing deck instead of widening that census, so nothing there is edited);
  `test_session_payload_schedule.py` :866-871's LAW 1 census (green; v3's T4r and W-F1a carry the status-bearing LAW 1
  check); WATCH `test_lodestar_schedule_page.py` `539 passed` (the largest-pair bound holds), `test_lodestar_schedule_actions.py`
  `44 passed`, `test_lodestar_server.py` `197 passed`.
- **BY CONSTRUCTION** `tests/lodestar/test_lodestar_pyz.py` (the archive's lockstep): REBUILD NEEDED at carry-in.
- **RUN AFTER THE BATTERY, on the v3 prototype** (the archive rebuilt IN THE COPY): `test_lodestar_studio_browser.py`
  `80 passed`, `test_lodestar_schedule_page_browser.py` `162 passed`, `test_lodestar_page_space_browser.py` `76 passed`,
  `test_lodestar_pyz.py` `36 passed`, `test_lodestar_py310.py` `11 passed` (python3.10.20), and the LibreOffice interop
  file -> P4. STILL NOT RUN (UNVERIFIED, §9): every other `*_browser.py` (LODESTAR deck, frame, glyph_table, launch,
  page_hygiene, progress, schedule_card; the six `tests/web/test_onepager*_browser.py`).
- **P4** `tests/reports/test_pptx_libreoffice_interop.py::test_a_schedule_fed_compare_with_a_target_and_both_switches_survives_libreoffice`
  and `…::test_mutation_a_schedule_slide_restored_without_its_driving_slack_state_is_caught` (NEW — in no earlier list;
  needs LibreOffice). Red on v3 src: "the deck AS WRITTEN does not restore the session it was exported from:
  ['onepager_prior', 'onepager_current']" — its session TYPES 2026-03-16, so L1 records no status date. On a pristine
  copy of T: `21 passed` (so the two reds are DD's). RE-PIN: `_slide_of` blanks `status_date` EXACTLY where L1 says the
  record carries none (the PRIOR; every document of a session that typed its date) — nothing else; the explicit round trip
  at its :866 gains `status_date=None` with positive asserts (the session is typed, the live document has one, the
  restored has none). On v3: `21 passed in 5.94s`.
- **K moves on 2 of 72 files** (§4): no pin in the 52 files moved for it; a browser or interop pin of K on
  `Hard_File.mpp` / golden `fuse_hardfile/Hard_File` under the clock would move BY NAME (none found by grep in the
  LODESTAR browser files).

------------------------------------------------------------------------------------------------------------------
## 9. UNVERIFIED, and what would settle each

- **A7** "most recent version" = the CURRENT role — the operator's word (§11 Q1). Carried from R-84 / R-88 L5.
- **A8** what MS Project itself draws when a file's status date is NA (its own Current Date?) — MS Project on the
  operator's machine only (§11 Q2). LODESTAR cannot read the file's Current Date through the bridge (MPXJ writes the
  conversion clock).
- **A5's sub-case**: a status stamp at 00:00 (no instance in 72 committed files; census: 64 at 17:00, 2 at 07:00, 1 at
  08:00, 5 none) — one such file in MS Project would settle whether its red line sits on that date or the day before.
- The 1-day / ~2 pt offset of LODESTAR's line (drawn at the START of the day) from MS Project's (END of the day): measured
  on ONE axis (the operator's 13 months, CHECK.md of session 15); render-verify beside the operator's screenshot at
  carry-in. The operator's own file is NOT in this container (R-163): every check on it is UNVERIFIED this session.
- NOT RUN on the v3 prototype: the LODESTAR browser files other than studio / schedule_page / page_space (§8) and the
  six POLARIS² `tests/web/test_onepager*_browser.py`; the JS words W3 / W10 (palette, tour demo) are checked by
  `node --check` and by reading only — no browser assertion reads them; W9 / W10's README lines are not written. A10
  (T's reader on a v3 record) is by reading only. The FULL suite was not run (52 + 9 files were); CI is the judge.
- The 3.10 claim rests on `test_lodestar_py310.py` (`11 passed`, an archive rebuilt in the copy) and a 3.10
  `ast.parse(feature_version=(3, 10))` + `compile` of the 10 changed modules; the new code paths themselves were not
  executed under 3.10 (the py310 module runs its own population, not the witness module).
- T8 (the POLARIS² AST census: `status_date=` only in `lodestar_schedule.document` and `session_payload`) is DESIGNED,
  not prototyped; A3 holds by the unedited POLARIS² guards (data_date 7, source, page, compare_page, dd_line_ledger,
  dd_line_render, deck_page, matching_notice, change_log_complete — §8).
- `README.md` / `lodestar/README.md` / CONTRACT / ADR words: not written (DD-b and the lead's close-out).

------------------------------------------------------------------------------------------------------------------
## 10. RULINGS THE LEAD MUST MAKE (yes / no, one decision each, default in brackets, the measured reason beside it)

R-88's answers are CARRIED unless a line below changes one: L1 NO (as ruled — the record carries only the drawn date),
L2 YES, L3 YES, L4 YES, L5 YES, L6 YES, L7 YES, L8 YES (the orphan legend stays backlog), L9 (its shape: Q4), L10 YES.

- **Q1 F-1 — build the fourth basis `unrecorded` and its words W1u / W4u / W7u / W7c? [YES]** Measured on the v3
  prototype (wit.py and W-F1a/b): a Compare export restored without its files draws 2025-03-10; Swap then draws the
  clock — under v2's words the page said only "Prior and current swapped." (ATTACK-DD2 F-1); under v3 it says "The data
  date is now the computer's date: the restored file does not record the CURRENT schedule's status date. Load the
  schedule itself to use it.", on all three doors; typed-restore-then-clear the same. This is R-88 L1's own condition
  ("the page must SAY so where it bites"). The words are the operator's (§11 Q5). NO = L1's cost stays silent.
- **Q1b — W1u shows on EVERY restored schedule list without a recorded status date (an older record included), not
  only after Swap / clear? [YES]** It is true of each of them (the export did not record it), and a takeaway that says
  only "(the computer's date)" over a schedule whose own file has one is exactly F-1's silence. Measured: no existing
  test pins that takeaway (restore_api 15, restored_shading 57, lane S's files green unedited).
- **Q2 F-2 — re-pin the two typed-date round trips BY NAME (`_as_restored(..., typed=True)` + positive asserts),
  NOT `compare=False` on the field? [re-pin]** MEASURED (mutants on src-only copies): with the field COMPARING, the
  EXISTING round trip `tests/lodestar/test_lodestar_restore_api.py` catches M4 (the record drops the key: `3 failed`,
  [pptx] [xlsx] [pdf]) and M12 (the Excel door drops it: `1 failed`, [xlsx]); with `compare=False` the same file is
  BLIND to both (`15 passed`, `15 passed`). `compare=False` would take the field out of every `==` round-trip guard in the
  tree; the re-pin narrows exactly the two typed-date asserts L1 explains, with positive asserts added (P2, P4).
- **Q3 F-4 — ONE studio-state key `dataDateStatus`, present only while the page's document carries a status date,
  instead of v2's two unconditional keys? [YES]** Measured: `test_a_fitting_list_is_the_old_studio_plus_three_keys`
  green UNEDITED on v3 (`13 passed`); the JS needs only "is there a status date, and which" (palette W3, tour W10).
- **Q4 F-3 — the F3 re-pin with NO constant changed (`F3_STATUS` + `_status_taken_away` + `_dd_delta`), replacing
  R-88 L9's "pin the LTF pair anew"? [YES]** Measured: `30 passed` on v3; the old 52435142 digest and C''s
  `F3_MOVED_NOW` still hold over all 35 cases, and DD's bytes are checked to be EXACTLY old + the key (an independent,
  decoded oracle — never a digest printed by the code under test); red under M4 / M7 (§7).
- **Q5 P3 — `NEW_DOC` gains `"status_date": None` in `test_onepager_schedule_model.py` (a pin in no earlier list)?
  [YES]** It gains a name and asserts more (None on every Excel list, repr and hash as 2.4). Measured: `6 passed` on v3, `1 failed` on T.
- **Q5b P4 — the interop file's `_slide_of` blanks `status_date` exactly where L1 says no record carries it (the PRIOR;
  a typed session's documents), plus positive asserts at its :866? [YES]** Measured: red on v3 src unedited (`2 failed`),
  green on T (`21 passed`), green re-pinned (`21 passed`).
- **Q6 F-6 — W8 replaces ONLY the data-date part and keeps lane S's marking part and `KEPT_CUI` as lane S composes
  them? [YES]** Measured by W-F6: into a CUI session "… or the computer's date. This file was saved as Unclassified. The
  session stays marked CUI; …" and the session stays CUI (R-105 untouched); into an Unclassified session "… Marking
  Unclassified applied to both pages."
- **Q7 — the Title's `status` COPIED from the record's own key (one source)? [YES]** Equivalent through every real
  door (nothing typed <=> the record has the key); it removes a second place that could disagree. Mutant M7.
- **Q8 — the slide count K moving 2 -> 1 on `Hard_File.mpp` and golden `fuse_hardfile/Hard_File` (status date
  2026-07-07: the axis no longer widens to the clock) is ACCEPTED as the typed-date geometry, not a defect? [YES]**
  Measured: no test of the 52 + 9 files run moved for it; the census lists exactly these two (§4).
- **Q9 — DD-b corrects the sentences DD makes false IN the change (R-97): the TOUR's `datadate` entry, the JS tour line,
  `lodestar/README.md` :14 and :95? [YES]** The README lines are written by the builder, read by the lead at carry-in.
- **Q10 — T8 (the POLARIS² AST census) is built in DD-a though not prototyped here? [YES]** A3 holds today by the
  unedited POLARIS² guards (8 files green on v3); T8 is what makes it a pin.
- **Q11 — order against lane P (JS :798 beside DD's :800; `lodestar_launch.py`, `server.py`, `lodestar_studio.py` in
  different functions): the lead's carry-in order, and the second lane three-way-merged by the lead reading both
  hunks? [the lead's order; no measurement favours either]** Lane R already orders R3 / R4 AFTER DD (DESIGN-R §9).

------------------------------------------------------------------------------------------------------------------
## 11. Questions only the operator can answer (carried from v2 §8; plain words)

- Q1 (A7) "When you compare two files, the red line starts at the status date of the file in the CURRENT slot (Swap
  moves it). Is that what you meant by 'the most recent version' — or the later of the two status dates, whichever slot
  it is in?" [the CURRENT slot]
- Q2 (A8) "If a file has no status date, the line starts at today's date, as now. MS Project uses its own 'Current
  Date' there, which LODESTAR cannot read from the file. Is today's date all right?" [yes]
- Q3 "If the CURRENT file's status date is earlier than the PRIOR's, the studio warns that the slots may be swapped.
  Keep it?" [yes]
- Q4 (optional) "The slide says 'data date 2/7/25' exactly as when you type the date. Should it say the date came from
  the file?" [no change to the slide]
- Q5 (NEW, the words of F-1) "After you restore an exported slide WITHOUT its .mpp, LODESTAR knows only the status
  date the slide drew. If you then Swap, or clear a date you had typed, the line goes to today's date and the page
  says: 'the restored file does not record this schedule's status date — load the schedule itself to use it'. Are
  those words all right?" [yes]
