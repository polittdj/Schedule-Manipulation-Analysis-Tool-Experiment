# ATTACK-DDR — DD (DESIGN-DD-v3) and lane R's R3 + R4 (DESIGN-R-v2), attacked together before the lead rules (QC-3)

Attacker DDR-A, session 19 (lead A185), 2026-12-17 13:16Z-14:00Z (times from `date -u`), Opus 5.5. Brief:
`$B/lanes/DDR-ATTACK.md`. Nothing tracked was edited; nothing was committed or pushed. Every printed line below has its
command and context in `$B/notes/DDR-A.md`; the probes are in `$B/scratch/DDR-A/probe/`, their logs in
`$B/scratch/DDR-A/runs/`, the patches in `$B/scratch/DDR-A/patches/`. Every Python run set
`PYTHONPATH=<copy>/src:<copy>/tests/lodestar:<copy>/tests` and printed `IMPORT <copy>/src/schedule_forensics/__init__.py`.

The trees (all detached `git worktree`s of /home/user/b738 at f197e16, mine):
- `a1` = f197e16 + DD-v3.patch (the DD-only prototype);
- `a2` = f197e16 + `wip/P-B.patch` + DD-v3 (three-way);
- `a3` = f197e16 + P-B + the R12 builder's live diff (`R12-snapshot-1317.diff`, read-only copy) + DD-v3 (three-way);
- `b1` = f197e16 + DD-v3 + R3 + R4 (R-proto-v2's hunks, split by DESIGN-R-v2 §9) + the two hand resolutions + my
  prototype of Q10b's record-key bound;
- `t0` = pristine f197e16 (the control). `m_*` = mutant copies.

Words: **PRODUCT** (the product does a wrong thing), **TEETH** (a check that cannot fail where it should), **TEXT**,
**NUMBERS**, **NOTE**. Default words are the operator's to change.

---------------------------------------------------------------------------------------------------------------------
## 1. APPLY ORDER on today's tree — SURVIVED (three hunks fail; each has a measured, minimal resolution)

How R3 and R4 were taken out of R-proto-v2: `probe/split_r.py` sorts each hunk by file and old line, as DESIGN-R-v2 §9
lists them. That gives R12 (18 hunks), R3 (13 hunks) and R4 (19 hunks). One server.py hunk (@@94, the imports) holds
both R2's `json_too_deep` and R4's `can_draw`. It is split: R12 keeps only `json_too_deep`, which is also what the
R12 builder's live diff does (server.py :99), and R4 gets a three-line import hunk. The split is faithful: R12 then
R3 + R4 applied to f197e16 gives a tree byte-identical to the whole patch applied there (`SPLIT == WHOLE
(byte-identical result)`).

| step | printed | verdict |
|---|---|---|
| DD-v3 on f197e16 | `a1 CLEAN` | applies |
| DD-v3 on f197e16 + P-B.patch | ONE failed hunk: `error: patch failed: src/schedule_forensics/web/static/lodestar_studio.js:797`. P-B changes :798 ("Print every slide (Edge or Chrome)") and DD changes :800 (the palette's data-date line). Every other hunk applies with offsets. | resolution: `git apply -3` gives rc=0 with NO conflict markers, and both lines are kept (lines 797-801 printed). `node --check` passes. |
| DD-v3 on the lane P fix round's live tree (`PB-snapshot-1317.diff`: 15 files, ci.yml included) | the same single JS failure | the same resolution |
| R1 + R2 (R12's live diff) against DD | f197e16 + P-B + R12 snapshot + DD-v3: ONLY the JS hunk fails. The functions are disjoint. session_payload: R12 :75 / :151 / :440 / :478 (`parse_payload`, `_check_rows`, `json_too_deep`) against DD's `build_payload`, `schedule_from_record`, `_schedule_settings`, `_schedule_from_sheets` and `restore_payload`. server.py: R12 `_json_body` against DD's `_dates`, `_studio`, `_preview` and `_get`. | no collision |
| R3 on f197e16 + DD | `error: patch failed: src/schedule_forensics/web/lodestar_studio.py:691`: `page_model`, where DD's W6 block and R3's `_headed_notices` line go in at the same place | resolution: keep both. R3's `model.notices += _headed_notices(st, model)` goes after DD's W6 block, before `model.banner, …` |
| R4 on f197e16 + DD | `error: patch failed: src/schedule_forensics/lodestar/server.py:897`: `_preview`. DD rewrote `if got is not None: today = got[0]; copy.onepager_today = today` to `copy.onepager_today = got[0]`. | resolution: `if got is not None and can_draw(got[0]): copy.onepager_today = got[0]`. This keeps DD's form, in which the date is decided on the COPY later (M14). |
| R3 + R4 on the full chain (P-B + R12 snapshot + DD) | the same two failures, and nothing else | the same resolutions |
| the resolved R3 + R4 (`patches/R34-on-DD-resolved+Q10b.patch`, 33 hunks, 11 files) | `git apply --check` is clean on f197e16 + DD-v3 AND on f197e16 + P-B + R12-snapshot + DD-v3(-3) | ready for the builder |

**The planned order (P, then R1 + R2, then DD, then R3 + R4) HOLDS.** No step's prototype stops applying except at the
three named hunks. Each resolution keeps both lanes' edits.

The combined tree `b1`, checked:
- `ruff check .`: "All checks passed!"; `ruff format --check src tests`: "897 files already formatted".
- **mypy 2.5.0** (CI's version, R-176; the lead's venv): "Success: no issues found in 195 source files".
- Pins, one pytest at a time (`runs/pins_b1.txt`): status_date 25 passed, lane_s_dates 43, deck_exports 30,
  session_payload_schedule 94, schedule_model 6, restore_api 15, restored_shading 57, deck_studio 13, intake 38,
  lane_s_restore 13, lane_s_marking_doors 100, LibreOffice interop 21.
- `test_lodestar_schedule.py`: "1 failed, 22 passed", which is R3's KNOWN pin
  `test_a_duration_extra_is_shown_by_display_g35s_named_exception` (DESIGN-R-v2 §8: not in the prototype patch).

---------------------------------------------------------------------------------------------------------------------
## 2. THE KNOWN CONFLICT: DD-v3 F-8 against R-v2 A-2 / Q10b — FELL for DD alone, SURVIVED for DD + R3 + R4 + Q10b

**A premise the brief carried FELL first.** The far dates the brief names (StatusDate 9999-06-30 and 0001-01-01, record
key 9999-12-31, typed 9999-06-30) cause NO HTTP 500 when the data end in 9998-12 (`doors_DD.log`: 0 of 11 at those dates).
The layout widens to the data date only within about 183 days of the data. So the crash class needs a date that close.
I used **9999-03-01**, the date R-v2's W23 uses; the tasks run 9998-12-22 … 26.
- 0001-12-31 with rows moved to 0002-01 did not crash either: 0 of 11 on every carrier.
- **TEETH consequence for the builder:** a witness for this class that uses only 9999-06-30 or 9999-12-31 would be
  green on the defective tree. Each witness must use a date the layout actually widens to.

Every door, `probe/doors.py` + `doors2.py` + `apitoday.py`. Each door is driven in a fresh in-process server, then 11
routes are fetched: the two pages, `/api/state` for both pages, the three exports of each page, and `/launch`.

| door | DD only (`a1`), HTTP 500s | DD + R3 + R4 + Q10b (`b1`) |
|---|---|---|
| Timeline upload, StatusDate 9999-03-01 | 5/11 | refused: "Far.xml was not loaded: it holds a date no slide can draw — a slide draws dates from 0002-01-01 to 9998-12-31 only." |
| Compare CURRENT upload, 9999-03-01 | 5/11 | refused, same words |
| Compare PRIOR upload, then Swap | 5/11 after Swap | refused at the upload; Swap then says "…now the computer's date." |
| type a date, then clear back to the status date (both pages) | 5/11 | the file never loaded; 0 |
| restore, record `status_date` 9999-03-01: pptx, pptx with no record (Title only), pdf, xlsx × Timeline / Compare | 8 doors × 5/11 = 40 | each refused: "Nothing restored from r.pptx: the record's list schedule carries a status date — a slide draws dates from 0002-01-01 to 9998-12-31 only." (Compare: "the record's current schedule …") |
| restore, record `status_date` 9999-12-31 / 9999-06-30 / 0001-01-01, all carriers | 0 (too far to widen) | refused by the same words |
| the page's control, typed 9999-03-01 (form route, both pages) | 5/11 each (T's class, A-2) | "Data date not applied — a slide draws dates from 0002-01-01 to 9998-12-31 only." |
| `/api/today` (the studio's JSON door) | entry 500 + 5/11 on each page | 200, the toast refuses by the same words |
| `/api/preview`, proposed today 9999-03-01 | entry 500 | 200; not taken, so the copy's own date (9998-12-30) is used |
| the record's top-level `today` 9999-06-30 (a typed export) | 0 (too far) | refused: "…the record's data date is outside the dates a slide draws (…)" |

Totals:
- DD only: `TOTAL DD-only {'entry500': 1, 'route500': 35, 'lines': 60}` + `TOTAL2 {'route500': 40}` + 2 entry 500s and
  10 route 500s on `/api/today`.
- **DD + R3 + R4 + Q10b: `TOTAL … {'entry500': 0, 'route500': 0, 'lines': 60}` and `TOTAL2 {'route500': 0}`.** Every
  refusal is by name, and `echoed=False` on every refusal line (no value from the file or the request is in the words).

**Q10b's record-key bound is NECESSARY, and R-proto-v2 does NOT carry it.** DESIGN-R-v2 §12 says it is owed after DD.
- The mutant `m_noQ10b` is `b1` without my two lines, so it is R-proto-v2 as written, plus DD. It still gives
  `TOTAL2 {'route500': 40}`: the eight restore carriers, 5 of 11 routes each.
- With the bound (`schedule_from_record`, after the `_iso` read: `if not can_draw(status_date): raise
  PayloadError(f"{where} carries a status date — {OUTSIDE_DRAWN}")`), the refusal is judged BEFORE the session is touched
  (E-14-F1's order). `probe/untouched.py`: `b1` "REFUSED … untouched: True"; `m_noQ10b` "RESTORED (no refusal) |
  untouched: False".
- R4's builder must build this, with its witness: the eight carriers × 9999-03-01, red on DD + R4 without it.

**Doors that NEITHER design bounds: NONE found.**
- grep: the data date is assigned only at server.py `_preview` (R4), `set_today` (R4) and `restore_payload` (R4).
- A status date is set only by `lodestar_schedule.document`. Its schedules all come through `intake.read` (R4):
  `lodestar_actions` :399 / :428, and `remap` re-uses the held schedule.
- A status date is also set by `schedule_from_record` (Q10b). The record, the Title (through `_payload_from_deck`) and
  the Excel settings row all reach it.
- StatusDate 0001-01-01 is read as absent: the reader treats a year before 1985 as no date. It gives the clock and no 500.

---------------------------------------------------------------------------------------------------------------------
## 3. R-178 answer 2: "leave the ability for the user to adjust it" — SURVIVED (no PRODUCT hole); TEETH gap

`probe/typed.py`. On `a1` (DD only): **34 checks pass.** The 2 that fail are item 4's. On `b1`: the same 34 / 2.
- **Timeline.** A typed date wins over the status date and over the clock in each of:
  - the state: 2025-02-07 becomes 2025-01-15;
  - the takeaway: `('2025-01-15', 'set with the Data date control')`;
  - the slide legend `['1/15/25']`;
  - the record (`today` 2025-01-15, no `status_date` key);
  - after a reload;
  - on Compare too (one setting);
  - when later than the clock (2026-10-20);
  - after a NEW schedule is loaded (W5);
  - through `/api/today`, the door the JS uses.
- **Timeline, clearing.** Clearing returns to the (new) file's status date, 2025-03-10. The words: "Data date cleared — on
  this page the red line is drawn at the file's status date, 2025-03-10; …".
- **Compare.** The typed date wins, survives Swap and survives a reload. Clearing after Swap gives the new CURRENT's
  status date (2025-02-07).
- **After a restore.** This holds for a typed deck, a default deck and a deck that lost its record (Title only). Typing
  wins and survives Swap. Clearing gives the Title's status date, or the clock with W4u: "Data date cleared — the red line
  is drawn at the computer's date: the restored file does not record the CURRENT schedule's status date. Load the
  schedule itself to use it."
- **Red first.** On `t0` (pristine) the same probe prints "SUMMARY 22 pass / 14 fail": every status-default check and
  every alert check is red.

**TEETH (F3).** I built mutants of DD's seam (`onepager_common.data_date`) and ran DD's own witness module against them:
- MT1 (the status date before the typed date, both pages): "3 failed, 22 passed" (T4, W9, T7p).
- **MT2 (the typed date ignored on the Timeline only): "2 failed, 23 passed"**, and only W9 (the launch tile's text) and
  T7p (preview) go red.
- No DD witness asserts the Timeline's state, takeaway, slide or record under a typed date over a status date.
  `typed.py` on MT2 prints 10 FAIL (state, takeaway, legend, reload, new load, `/api/today`, Title-only restore).
- R-178 requires a witness here, not a reading. The builder adds the direct witness, on both pages, after Swap and after
  a restore.

Two NOTES, not holes:
- **F7.** If a date is typed and then a NOT-typed export is restored, the session goes to that export's status date
  (`2025-02-07 chosen: False`). The export's setting replaces the typed one. That is T's semantics, and W8 says it.
- **F8.** On a page whose file has a status date, the only way back to the computer's date is to TYPE today (W3: "No
  second button"). That typed date then stays fixed and does not advance with the days. The operator's "adjust" is met;
  the clock as a live default is gone for status-bearing files. The operator may want a "Use the computer's date" second
  action. I did not build it.

---------------------------------------------------------------------------------------------------------------------
## 4. R-178 answer 3: CURRENT earlier than PRIOR shows the alert — FELL under a typed date (PRODUCT)

`probe/typed.py`. These PASS: the reversed load order shows the alert; after Swap (the roles now right) there is none;
after Swap back it is there again; an unmapped pair loaded CURRENT first shows it; `/api/state` carries it (the JS page);
the archive under 3.10 shows it (`C W6 alert = True`).

**FAIL 1 — PRODUCT (F1).** `FAIL A typed date: alert still shows (operator: 'alert the user'): got=False want=True`.
- DD's `page_model` builds W6 only `if model.page == "compare" and st.onepager_today is None`. Once the analyst types any
  date, the alert disappears, though the roles are still reversed.
- The roles matter whatever the data date: the slide's PRIOR / CURRENT labels and every slip are computed CURRENT against
  PRIOR. The operator's rule is unconditional: "if it is then alert the user".
- Remedy (default words): drop the typed-date condition. Under a typed date the words drop the clause that is false
  there: "The CURRENT schedule's status date (X) is earlier than the PRIOR's (Y). Swap if the roles are reversed."
- Witness: a reversed pair + a typed date shows the alert on the page and in `/api/state`. Mutant: the guard put back
  goes red.

**FAIL 2 — L1's cost, a ruling (F6).** `FAIL A restored reversed pair: alert: got=False want=True`.
- The ruled L1 records only the drawn slot's status date, so a restored PRIOR has none. The alert cannot fire after any
  restore.
- LAW 1 check, `probe/law1_w6.py`: W6 is on the page, and the PRIOR's 2025-03-10 and 3/10/25 are in no byte of the pptx,
  the inflated pdf streams or the xlsx. That is why the alert cannot travel.
- Recommend: accept, and name it in the ADR and the README limits. The alternative, a "roles reversed" flag in the
  record, would carry a relation derived from the PRIOR's date: the operator's call, not built.

---------------------------------------------------------------------------------------------------------------------
## 5. RULINGS — attacked where a probe was cheap

| ruling | recommend | the measured reason (printed) |
|---|---|---|
| DD Q1 (`unrecorded` basis, W1u / W4u / W7u / W7c) | YES | W7u printed after restore + Swap on all carriers (`doors_DD.log`: "…the restored file does not record the CURRENT schedule's status date…"); W4u after typed-restore + clear (typed.py). R-178: YES provisionally; the words stay default. |
| DD Q1b (W1u on every restored list with none recorded) | YES | `C restored then swap = ('2026-12-17', True)` on the archive (3.10 = 3.13): the page says "does not record". |
| DD Q2 (re-pin, not `compare=False`) | re-pin | combined tree: session_payload_schedule 94, restore_api 15. I did not re-measure `compare=False` (DD-F2's mutants stand as testimony). |
| DD Q3 (one key `dataDateStatus`) | YES | deck_studio 13 passed on `b1` |
| DD Q4 (F3 re-pin, no constant changed) | YES | deck_exports 30 passed on `b1`, with R3's headings present |
| DD Q5 (P3 `NEW_DOC`) | YES | schedule_model 6 passed on `b1` |
| DD Q5b (P4 interop) | YES | `21 passed in 10.75s` on `b1` (LibreOffice present) |
| DD Q6 (W8 keeps lane S's words) | YES | doors log: "No data date was set in the export: each page draws … Marking CUI applied to both pages."; lane_s_marking_doors 100 and lane_s_restore 13 on `b1` |
| DD Q7 (Title copied from the record) | YES | not attacked; DD-F2's M7 stands |
| DD Q8 (K 2 -> 1 on Hard_File) | YES, it IS the typed-date geometry; PIN THE CLOCK | `t0` (pristine) with the status date TYPED: Hard_File.mpp and golden Hard_File "clock K/sh/nm (2, 0, 0) \| default (1, 0, 0)", the same as DD's default. At clock 2027-06-30 `K_moves: []`: the list depends on the clock (F4) |
| DD Q9 (DD-b corrects the sentences it makes false) | YES, plus TWO more (F5) | `set_today`'s docstring ('"clear" returns the slides to the computer's date', a1 onepager_actions :426) and `OnePagerSession.onepager_today`'s comment (':: ``None`` is the computer's date', a1 onepager_common :152-153) are false under DD and in no list |
| DD Q10 (T8 built in DD-a) | YES | not prototyped by anyone; A3 holds by the POLARIS² guards only |
| DD Q11 (order against lane P) | P first, then DD with `git apply -3` | one JS hunk; -3 rc=0, no markers, `node --check` OK |
| R Q3 (the day in the label) | YES | R3's pin moves as designed (1 failed on `b1`, by name); deck_exports 30 (no F3 case carries a duration extra) |
| R Q4 (the drop's sentence counts only) | YES | not attacked: no cheap probe; its LAW 1 reason stands |
| R Q6 (headed notice in the boot JSON) | YES | not attacked; the labels already stand on the page |
| R Q9 (0002-01-01 … 9998-12-31) | YES | 9999-03-01 crashes on DD only (5/11 at every door); 9998-12-29 typed draws (doors). The lower edge did not reproduce through a status date (0001-12-31 with rows in 0002: 0/11); R-F's window measurement stands as testimony |
| R Q10 (bound the data date) | YES | DD only: control 5/11, `/api/today` entry 500, preview entry 500; `b1`: refused, 0 |
| **R Q10b (StatusDate at intake + DD's record key)** | **YES, and R4 must ADD the record-key half** | `m_noQ10b` (R-proto-v2 + DD): 40 route 500s on 8 carriers; with it 0, and untouched True. The intake half is in R-proto-v2 and works. |
| R Q12 (no headings on the take-fields panel) | NO, as designed | not attacked |
| R Q13 (`d = 8.33 h`) | no change | not attacked |
| R Q16 (lane_s_dates moves BY NAME) | YES | `43 passed` on `b1` (DD's W8 `getattr` + R4's edges together) |
| NEW N1 (F1): W6 regardless of a typed date | YES | §4 FAIL 1 |
| NEW N2 (F6): no alert after a restore, as L1's cost | accept and disclose | §4 FAIL 2, law1_w6.py |
| NEW N3 (F3): a direct typed-wins witness | YES | MT2 "2 failed, 23 passed" |
| NEW N4 (F4): commit the census, pin its clock, define "shaded" | YES | §6 |

---------------------------------------------------------------------------------------------------------------------
## 6. Anything else load-bearing

**The NUMBERS line (F4), re-run on f197e16 + DD.** `probe/census.py` is my re-creation: every tracked MSPDI plus
every tracked .mpp, each through `lodestar.intake.take` (the bridge, converter db634566), every task mapped in memory, the
deck at the clock (2026-12-12) and at the seam's default.
- Printed: `TOTAL DD-proto {'files': 71, 'read': 71, 'status': 66, 'differ': 0, 'shaded_clock': 10375, 'named_clock':
  274, 'shaded_default': 10375, 'named_default': 274, 'K_moves': [('00_REFERENCE_INTAKE/mpp/Hard_File.mpp', 2, 1),
  ('tests/fixtures/golden/fuse_hardfile/Hard_File.mspdi.xml.gz', 2, 1)], 'seam_eq_status': 66}`.
- The 72nd file, `NEGFLOAT_SubDay_Probe.xml` (my 4 KB-head filter missed it), was run alone: status 2026-03-02 08:00,
  SAME.
- So: **72 files · 67 with a status date (64 at 17:00, 2 at 07:00, 1 at 08:00, 5 none) · default == status on 67 ·
  differ 0 · named 274 · K moves on exactly DD's 2 files.**
- **SHADED differs by instrument.** My count is placed items with `done_x` on every page: 10,375. DD-F2's was
  `page_model`'s: 8,688. Clock == default under both.
- **DD's census script is NOT on disk** (session 18's scratch is gone; it is not under session18/). So DESIGN §4's
  "the verifier re-runs it on the built tree" has nothing to re-run.
- **K_moves depends on the clock** (clock 2027-06-30: `K_moves: []`).
- Remedy: commit the census (as `.py.txt` in the notes, or as a Java-gated test) with its clock pinned at 2026-12-12 and
  "shaded" defined.

**The archive under python3.10 -I.** I built `b1`'s archive in my worktree: "wrote lodestar/LODESTAR.pyz (1,974,161
bytes, 59 members)". It ran as a PROGRAM under `python3.10 -I` (3.10.20) and under 3.13.18, driven over HTTP by
`probe/pyz_drive.py`. Every DD path gave the same answer on both:
- the Timeline default 2025-02-07, typed 2025-01-15, cleared back;
- Compare 2025-03-10, then 2025-02-07 after Swap, with the W6 alert;
- exports 200; the pptx and xlsx restores; W1u after restore + Swap;
- a record `status_date` "20250207" refused by `_iso`'s name on 3.10;
- StatusDate 9999-03-01 refused; preview 200.
- DIGEST md5 `2c4f8199184e69dd7fb48cf9bbd41521` on BOTH interpreters.

**Environment NOTE (F9).** One of my mutant runs printed "[agent-proxy] … 20 connections … www.google.com:443 rejected".
At 13:31Z the other lanes' chromium-headless-shell processes were running (`ps`). None of my commands start a browser,
and no LODESTAR source names that host. The attribution is UNVERIFIED and is not a product finding. The lead may want the
browser batteries checked for outbound attempts (they were refused by the proxy).

---------------------------------------------------------------------------------------------------------------------
## 7. Findings (by class)

- **F1 PRODUCT (item 4).** A typed data date hides the reversed-roles alert (W6). The guard is `st.onepager_today is
  None`. Fix in DD-b, with a witness and a mutant.
- **F2 NUMBERS / LAW 2 (item 2).** Q10b's record-key bound is necessary and is missing from R-proto-v2 (40 HTTP 500s
  without it). R4 builds it in `schedule_from_record`, with its witness (8 carriers × 9999-03-01) and a mutant.
- **F2b TEETH.** Far-date witnesses must use a date the layout widens to (9999-03-01). 9999-06-30, 9999-12-31 and
  0001-01-01 give 0 HTTP 500s on the defective tree.
- **F3 TEETH (item 3).** No DD witness pins a typed date over a status date on the Timeline. MT2 is caught only by W9 and
  T7p. Add the direct witness.
- **F4 NUMBERS-line instrument.** The census script is lost, K_moves depends on the clock, and "shaded" is
  instrument-specific. Commit the census, pin the clock, define the count.
- **F5 TEXT.** Two sentences DD makes false and does not list.
- **F6 NOTE / ruling.** No alert after a restore (L1's cost). Accept and disclose.
- **F7 NOTE.** A restored not-typed export replaces a typed date (T semantics; W8 says so).
- **F8 NOTE / operator.** With a status date, the live clock is gone as a default (typing today pins it).
- **F9 NOTE.** Proxy refusals from other lanes' Chromium.
- **F10 NOTE.** R3's known pin is red on the combined tree, as designed.

## 8. UNVERIFIED (what would settle each)

- DD-v3 §10 Q2's `compare=False` measurement, Q7 (M7), R Q4 / Q6 / Q12 / Q13: not re-run. DD-F2's and R-F's mutants are
  testimony. The builders re-run them red by name.
- The browser batteries (every `*_browser.py`) on the combined tree: not run (no claim needed one; 4 shared CPUs). The JS
  palette line after `-3` was checked by `node --check` and by reading only.
- The full suite on the combined tree: not run (16 files were). CI is the judge.
- The lower edge (0001 / 0002) through a status date: no 500 reproduced, so the bound there rests on R-F's window
  measurement.
- My Q10b words are a prototype ("the record's {slot} schedule carries a status date — …"). R4's builder words them.
- The 3.10 run drove the archive over HTTP for the listed paths only. DD's witness module itself was not run under 3.10.
- F9's attribution (which process tried to reach www.google.com).
- The operator's own file: not in this container (R-163). A7 and A8 are answered by R-178. The 00:00 stamp sub-case: no
  instance in the 72 files.
