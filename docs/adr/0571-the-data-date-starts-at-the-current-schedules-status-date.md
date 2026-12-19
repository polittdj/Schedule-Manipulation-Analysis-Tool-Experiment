# ADR-0571 — The data date starts at the drawn schedule's status date (on Compare, the CURRENT's): a date the analyst types wins on both pages, the computer's date stands where a file has none, and a CURRENT earlier than its PRIOR is always called out (lane DD)

**Status:** Accepted · **Date:** 2026-12-18 · **Amends:** ADR-0541 §1 ("`onepager_today` is the operator's data date
… `None` the computer's date" — `None` now means "the drawn schedule's status date, else the computer's date"; the
amendment block stands at the head of ADR-0541) · **Part of:** ADR-0575 (LODESTAR 2.5.0, the unit) · **Rulings:** R-84
(3), R-88 (L1-L10), R-178 (the operator's answers), R-180 (DD-v3 §10 Q1-Q11; F1, F3-F10), R-186, R-187, R-189, R-191,
R-192, R-193, R-195, R-202 · **Version:** LODESTAR 2.5.0 (`lodestar/LODESTAR.pyz` of the frozen head 419c1e0, sha256
`4f34c4f2…cf1b`) · package: 1.0.321, set by the close-out (R-202 (b); `main` reads 1.0.320 on 2026-12-18)

> Rulings and agents as ADR-0569's note says. DD's RETURNs: `session19/lane-notes/DD-*` (DD-B, DD-V1, DD-FIX1, DDR-A)
> and `session20/lane-notes/DD-*` (DD-FIX2, DD-RV1, DD-V2, DD-FIX3, DD-RV2). The committed census instrument:
> `session20/dd-instr/census_dd.py.txt` with its two outputs. Tree facts marked "(tree)" checked against 419c1e0.

## Context

The operator, R-84 (3): "3 yes - and if comparing files I want you to use the most recent version". Before this lane the
data date defaulted to the computer's date although a schedule stores MS Project's own red line (`<StatusDate>`): the
operator's Large Test File stores 2025-02-07, so no line was drawn where MS Project draws it until the analyst typed one
(R-80 probe (ii)). The data-date line, its legend entry, the subtitle's "data date X" and the takeaway are read as facts:
a NUMBERS line (LAW 2).

The operator's answers to the lead's questions, verbatim (R-178, typed ~13:05Z 2026-12-17): "1. Yes  2. Yes - but leave
the ability for the user to adjust it.  3. The current status date should never be earlier than the priors but if it is
then alert the user.  4. I don't understand your question. Go with YES for now but we may end up changing this later.
5. YES  6. Do whatever the best practice would tell you to do in a situation like this."
So: (1) the CURRENT slot's status date (Swap moves it); (2) today's date when a file has none — AND the analyst can always
adjust: a typed date wins over the status date and the clock on both pages; (3) the reversed-roles alert stays,
unconditionally (R-180 F1: it must show under a typed date too); (4) the F-1 words (the `unrecorded` basis) are kept
PROVISIONALLY — the operator did not understand the question; it is re-asked in plainer words with a screenshot at the
hand-over (open at R-201).

## Decision (DESIGN-DD-v3 §0, as ruled and built)

1. `OnePagerDoc.status_date` (last field, `None` default, `repr=False`; tree: reports/onepager.py :649) = the schedule's
   StatusDate, its calendar date (never +1; a 00:00 or 07:00 stamp is its own day), set ONLY by
   `lodestar_schedule.document` and `session_payload.schedule_from_record` (an AST census test holds that).
2. A page's data date = the analyst's typed date, else the status date of the document THAT PAGE DRAWS (Timeline: its
   list; Compare: CURRENT), else the computer's date. One typed setting for both pages; a per-page default.
3. The basis has four values: `chosen`, `status`, `clock`, and `unrecorded` — the computer's date over a RESTORED list
   whose export did not record a status date, said where it bites (W1u / W4u / W7u).
4. The record carries `status_date` ONLY for the drawn slot, ONLY while nothing is typed, ONLY on a derived list; the
   Title's `status` key is copied from it; read by R-94's `_iso` (yyyy-mm-dd) or refused by name. R4 (ADR-0570) bounds
   it: a `status_date` outside 0002-01-01 … 9998-12-31 is refused, the session untouched.
5. The reversed-roles alert (W6) shows whenever the CURRENT's status date is earlier than the PRIOR's — typed or not (the
   words then drop "The data date follows the CURRENT schedule"); never on the slide; never in an export.
6. An Excel list, POLARIS² and every session without a status-bearing document: byte-identical (the studio state gains
   `dataDateStatus` only while the page's document carries one).
7. Words (all default): W1, W1u, W2 (takeaway), W3 (the clear control "File's status date" (tree:
   lodestar_studio.py :1013) / palette "Use the file's status date"), W4 / W4u (clear), W6 (alert), W7 / W7u / W7c
   (Swap), W8 (restore — as ruled at R-189 E8), W9 (launch tile), W10 (tour). The slide gets NO new words.
8. The census instrument is COMMITTED (`session20/dd-instr/census_dd.py.txt`, its two outputs beside it) with the clock
   pinned at 2026-12-12 and "shaded" defined in its docstring (R-180 F4; R-189 (2): lost twice before).

## What was measured (figures as the returns print them)

| Agent | Model | What |
| --- | --- | --- |
| DD-B (builder) | Opus | witnesses `40 passed`; pristine src + the build's tests `37 failed, 3 passed` (the 3 = guards); every mutant of DD-v3 §7 + MF1 / MF1b / MT1 / MT2 / MT8 red by name; census AFTER `{'files': 72, 'read': 72, 'status': 67, 'seam_eq_status': 67, 'differ': 0, 'shaded_clock': 10375, 'named_clock': 274, 'shaded_default': 10375, 'named_default': 274, 'K_moves': [Hard_File.mpp 2->1, golden Hard_File 2->1]}`, identical to pristine f197e16 with the status date TYPED (all 72 lines); archive as a program 3.10 == 3.13 DIGEST 45e42e4c…; POLARIS²'s guards green unedited |
| DDR-A (joint attack of DD-v3 + R3 / R4) | Opus | the apply order P -> R1+R2 -> DD -> R3+R4 survived; DD alone 35 + 40 route 500s and `/api/today` 500 at 9999-03-01; typed-wins survived (34 checks); F1 PRODUCT (a typed date HID the reversed-roles alert) (R-180) |
| DD-V1 (first verifier) | **Fable** (ADR-0564 met) | 0 PRODUCT; independent oracle (ElementTree `<StatusDate>`) vs what the product DRAWS: 72 / 72 state, legend, record, Compare; R-178 probe 108 checks 0 failed; LAW 1 differential byte-identical; 8 TEETH (V4 first), 2 TEXT, 5 NOTES (R-186) |
| DD-FIX1 | Sonnet | every DD-V1 survivor red by name (tests only) (R-189) |
| DD-FIX2 / DD-RV1 | Opus / Opus | E8 words (AST-proved words only); census rewritten, clock pinned, DD-B's NUMBERS line reproduced EXACTLY 72/72/67/67/0/10375/274; RV1 0 PRODUCT, 0 TEETH (R-191) |
| DD-V2 (second verifier) | **Fable** | 0 PRODUCT; 72 files: drawn date vs ElementTree's StatusDate `{'files': 72, 'with_status': 67, 'none': 5, 'alerts_expected': 3, 'alerts_seen': 3}`; `{'restores': 576, 'ok': 576, 'reexport_same': 432, 'reexport_checked': 432, 'bad': 0}`; the committed census reproduced on T and pristine (DIGEST 3b43c04825fb6117…); R-178 92 checks 0 bad (also on the archive rebuilt in a copy under python3.10 -I); random walk 3 x 300 ops BAD 0; LAW 1 differential 3.10 == 3.13; T-1 … T-4, TEXT-1 (R-192) |
| DD-FIX3 / DD-RV2 | Sonnet / Opus | 11 witnesses; X1, X2, X4a, X4b, X14, X15, Z2a each red by name; `73 passed in 239.62s` (62 old + 11 new); DD-V2's surviving list EMPTY (R-192) |
| Lead (carry-in 9ac9c8b) | — | `git apply -3` clean, 18 files; two onepager.py docstrings fixed (DDV1-X1, comment-only); local gate statics clean, 918 passed, 2 skipped (a first run spoiled by the lead's own `git reset` under it, re-run on a settled tree); pushed 05:45Z (R-192, R-193); pyz 1,988,875 B / 60 members (R34-V1 RETURN, 0b4dac7's) |
| CI on 9ac9c8b | — | CANCELLED as a whole at 07:12Z, 87 minutes in (three jobs at once; no push at that time; cause UNKNOWN to the lead); NOT re-run: "the freeze head gets the full CI 12/12 before the cut, which covers DD, R3 + R4, the icon and the version together" (R-195). CI on 419c1e0, read off the check-runs API: 7 of 11 check runs success, 4 still running at 16:27Z (the writer); 9 of 11 success, `test (3.11)` / `test (3.13)` running at 17:26Z (the ADRs' verifier). The hand-over was cut before CI finished, at the operator's word (TEST-BUILD.md). CI's final word is read off the pull request |
| R34-V1 / SRC-RV (on R3 + R4's tree) | Fable / Fable | DD's committed census on 0b4dac7 + R3 + R4: `diff` against the committed census_dd-T.txt EMPTY; `test_lodestar_status_date.py` 73 passed (R34-V1 §7); again on the freeze candidate's tree: 75 lines `diff` EMPTY, DIGEST 3b43c048…2ef (SRC-RV §4) |
| R34-V2 (on R3 + R4's tree) | Fable | DD x R4: the drawn data date == ElementTree's `StatusDate` at 9998-12-31; the slide says "data date 9998-12-31"; 8 DD x R4 scenarios (status date at the bound, typed wins, alert, Swap, undo / redo, restore) 0 x 500 (R34-V2 §2) |
| DELIVERY-PROBE (the hand-over zip, 3.13 and 3.10) | not recorded | the Large Test File's data date shows 02/07/2025 = its StatusDate, not chosen; a value set at once 2025-03-14 -> "set with the Data date control", "File's status date" puts back 2025-02-07; Compare with the roles reversed shows the alert, Swap gives "The data date is now the CURRENT schedule's status date, 2025-03-10."; under a typed date the alert drops its middle clause; six restores on 3.10 each with W8's words (DELIVERY-PROBE §3, §4, §6) |

## What fell (QC-3)

- **"A data date at the status date moves which bars are shaded and named"** (ATTACK-DD2 3 (a)) FELL: 10,375 shaded /
  274 named under the clock AND the default, file by file. What DD moves is the LINE, its legend date, the subtitle and —
  through the axis — the slide count K (exactly two files: Hard_File.mpp and the golden Hard_File, 2 -> 1).
- **"The data date needs no bound"** (DD-v3 F-8) FELL for DD alone: 35 route 500s + an entry 500 and /api/today 500 at
  9999-03-01 (DDR-A, R-180) — closed by R3 + R4's bound (ADR-0570), not by this lane.
- **The typed-date guard on the alert** (`st.onepager_today is None`) FELL to the operator's answer 3 (R-180 F1, PRODUCT):
  dropped; the alert shows under a typed date with the clause removed.
- **THE LEAD'S ERROR (R-189 -> R-192): the ruled equivalence "the xlsx draws no data date — byte-identical under V4"**
  FELL to DD-V2 T-1: the workbook is built from the deck laid out at the data date, and its Notes sheet states the slide
  count, which moves with the date (Hard_File K=1 at 2026-07-07, K=2 at 2026-12-12; on 6 of 12 ordered Compare pairs).
  The product was right; the lead's ruling and one docstring were wrong. Byte-identical on one pair was a sample, not an
  argument over the class. Witnessed by DD-FIX3.
- **"Census figures 8,688 vs 10,375"** — not a fall of the product: two instruments (DD-F2's vs DDR-A's) counted
  "shaded" differently; the committed instrument defines it (R-180 F4).
- **The census instrument survived its own loss only on the third writing** (R-189 (2)): never committed twice; now
  `*.py.txt` with its outputs.
- **THE LEAD'S ERROR (R-193): the lead ran `git reset` in the tree a gate was running on** — DD's first local gate run was
  void and re-run on a settled tree.
- Survived: A1 (the reader's status_date is the file's own), A3 (POLARIS² never holds one; T8 AST guard), A4 (one LODESTAR
  clock), A5 (the stamp's date part — 00:00 / 23:59:59 / 07:00 now witnessed by DD-FIX3), A6 (typed geometry == default
  geometry, 72 of 72).

## DISCLOSED LIMITS (accepted and disclosed)

1. **R-180 F6 — no alert after a restore**: an export records only the drawn slot's status date, never the PRIOR's, so
   after a restore the reversed-roles warning cannot show (in the README).
2. **R-180 F7 — restoring a nothing-typed export clears a typed date on both pages** (pre-existing rule; the restore
   toast says so) (DD-V2 N-2).
3. **R-180 F8 — on a page whose file has a status date, the only way back to today's date is to TYPE it**, and it then
   stays at that date (in the README). A possible operator question.
4. **DD-V2 N-1 — a deck's slide count is a function of the data date**: Swap or a typed date can change it (Compare 3 ->
   2 slides after Swap; Timeline Hard_File 1 -> 2 at a typed 2026-12-12); the workbook's Notes follow their deck.
5. **DD-V2 N-3 — a status date outside the plotted window is not drawn**, and the page says so; the legend still names it
   (m/d/yy). Dropping that legend entry is a NUMBERS design question (DD-3), not built.
6. **`unrecorded`** — a restored list whose export recorded no status date draws the computer's date and says so ("Load the
   schedule itself to use it").
7. **The F-1 words are provisional** (R-178 answer 4): the operator is re-asked in plain words with a screenshot; open at
   R-201.
8. **A data date TYPED digit by digit commits a date the person never typed** — found AFTER the freeze by DELIVERY-PROBE
   (its item 1, PRODUCT, pre-existing): `#lsToday` submits on every `change`, Chromium fires `change` once the field
   holds a complete date mid-typing, and the answer replaces the input and focuses its month segment, so every later digit
   lands in the month: typing 03142025 posted six dates and ended at 2025-05-07, CHOSEN. Measured the same on `main`'s
   released 2.4.0 archive (03142025 -> 2026-05-18) and on session 17's test build: NOT a 2.5 regression. A value set at
   once (the calendar button, the slider, a script's fill) works. **Ruled OUT of 2.5.0 by R-202 (a) and DISCLOSED as a
   known issue**: told to the operator with the hand-over (`session20/test-build/TEST-BUILD.md`: "use the calendar button
   or the slider"), who took the build with it listed. **Workaround: set the data date with the calendar button beside
   the date box, or with the slider — never type it digit by digit.** The fix is in the operator's request for the next
   build ("fix the program so that you can type a Data Date in manually and it shows correctly",
   `session20/NEXT-BUILD-REQUEST.md`). UNVERIFIED by a human hand in headed Chrome / Edge on Windows. DELIVERY-PROBE drove
   neither the calendar picker (a native popup) nor the slider: the workaround rests on its "one value set at once works"
   (the page's fill) and on SRC-RV's slider walked by keys (786 steps, 0 wrong; ADR-0570); the picker itself is UNVERIFIED.
9. The near-edge year-9999 class (DD-V2 N-4) is closed only with R3 + R4 (ADR-0570).

## Default words, the operator's to change

W1 "… the data date is 2025-02-07 (the file's status date)"; W1u "… (the computer's date: the restored file does not
record this schedule's status date)"; W2 "On this slide the data date is … (the CURRENT schedule's status date)."; W3
"File's status date" / "Use the file's status date"; W4 / W4u (clear); W6 "The CURRENT schedule's status date (…) is
earlier than the PRIOR's (…). The data date follows the CURRENT schedule — Swap if the roles are reversed." (heading
"Status dates"; DELIVERY-PROBE NOTE 6: the dash runs into a capitalised new sentence — cosmetic); W7 / W7u / W7c (Swap);
**W8 as ruled at R-189 (E8)**: "No data date was set in the export: each page draws its schedule's status date, or the
computer's date when its schedule has none (this page: <date | the computer's date>)." (tree: session_payload.py
:1457); W9 the launch tile ("2025-02-07 · file status date", "Timeline … · Compare …", "… · set by you", "… · computer
date"); W10 the tour's `datadate` entry.

## POLARIS behaviour changes

None measured. DD edits shared modules (`reports/onepager.py`, `reports/session_payload.py`, `web/onepager.py`,
`web/onepager_actions.py`, `web/onepager_common.py`, `web/onepager_compare.py`), but POLARIS² never holds a status date:
POLARIS²'s data-date / dd-line / deck / compare guards green UNEDITED (DD-B: data_date 7, source 61, page 10,
compare_page 18, dd_line_ledger 36, dd_line_render 4, deck_page 19, matching_notice 18, change_log_complete 12) and
`test_polaris_reaches_none_of_the_data_date_seam` (AST). `docs/DESIGN-SYSTEM.md`'s data-date sentence made true for
LODESTAR.

## Consequences

- Moved pins P1-P4 (deck_exports, session_payload_schedule, onepager_schedule_model, pptx_libreoffice_interop), each by
  name with the old line in a comment.
- `lodestar/README.md` carries the rule, Swap, the alert, F6 and F8.
- Stage E backlog: `session20/stageF/STAGE-E-BACKLOG.md` DD-1 … DD-5.

## UNVERIFIED

- For a .mpp the oracle is the vendored converter's MSPDI (no second .mpp reader exists in the container).
- A8 (what MS Project itself falls back to when a file has no status date) and the operator's reading of "the most recent
  version" as the CURRENT role (A7): the operator's machine only (R-88).
- The print sheet with lane P joined (DD-V2 p14 printed DD's tree alone; DELIVERY-PROBE printed the frozen archive's
  Compare with the status-date default: 2 marked sheets); Windows; the operator's files (their test; no tracked Large Test
  File carries their Text4 / Flag13, DELIVERY-PROBE).

## Amended 2026-12-19 by ADR-0577 (LODESTAR 2.6.0)

The text above is kept as written, so the record shows what was decided on 2026-12-18. The operator's next request
(item 5 of `session20/NEXT-BUILD-REQUEST.md`: "the status date … the same status date found in the most recent .mpp
file", their answer 2 of the same day: "most recent" = the file with the LATEST status date, not the last uploaded)
changed the following; each is built and pinned in `tests/lodestar/test_lodestar_status_date.py` and
`tests/lodestar/test_lodestar_drawn_dates.py`:

- **Decision 2** — on Compare the page's default data date is the status date of the **later** of the two schedules,
  whichever slot holds it (`session_payload.status_slot`, `onepager_common.page_status_doc`): the PRIOR's only when a
  CURRENT is loaded and the PRIOR's date is later than the CURRENT's or the CURRENT has none; a tie, or neither, as
  before. The Timeline is unchanged; a typed date still wins on both pages; the computer's date still stands where no
  file has one. The title of this ADR ("on Compare, the CURRENT's") no longer holds.
- **The exception (lead ruling A187)** — where EITHER Compare slot holds a restored list whose export recorded no
  status date (`status_unrecorded`, moved to `session_payload`), its date is unknown, not absent: the page keeps 2.5's
  rule exactly, the CURRENT's.
- **Decision 3** — the basis `status` now also covers the PRIOR's date (the words say whose).
- **Decision 4** — the record no longer carries `status_date` only for the drawn slot: on Compare **each** slot's own
  file's date is recorded (each only where its file has one, only while nothing is typed, only on a derived list), and
  the Title's `status` key is copied from the same dictionary. A restore with both recorded draws the date the export
  drew (the later one). A record made by LODESTAR 2.5 holds only the CURRENT's: it restores exactly as under 2.5
  (measured: real 4dc85376 exports of both pair orders, restored under 2.5 and under 2.6, identical date, status and
  alert).
- **Decision 5** — the reversed-roles alert is unchanged in when it shows; its words changed (W6).
- **Words** — **W2** (takeaway) names the later one: "(the PRIOR schedule's status date, the later of the two)" /
  "…, the only one of the two" (the CURRENT has none), else as before. **W4** (clear): "drawn at <whose status date>,
  <date>". **W6**: "The data date is the later one, the PRIOR's." (was "The data date follows the CURRENT schedule —").
  **W7** (Swap): "The data date stays at <whose>, <date>." when Swap leaves it (the usual case now), 2.5's W7 / W7u / W7c
  where it moves (restored-unrecorded cases). **W8**'s "(this page: …)" reads the later slot's date. **W10** (tour):
  "(on Compare, the later of the two)". W1u, W3 and W9 are unchanged.
- **DISCLOSED LIMIT 1** (no alert after a restore) is **lifted** for an export made by 2.6, whose record holds both
  dates; it stays true for an export made by 2.5 or earlier (the PRIOR's date was never recorded).
- **DISCLOSED LIMIT 8** (a data date typed digit by digit commits a date never typed) is **FIXED**: a typed date is set
  once, on Enter or when focus leaves the box (`static/lodestar_studio.js`, `todayKeyed`). Measured in a headless
  Chromium only; Edge / Chrome on Windows UNVERIFIED (ADR-0577).
- DISCLOSED LIMIT 3 (the only way back to today's date is to type it) stands, and typing it now works. Limits 2, 4, 5,
  6, 7 and 9 are unchanged; limit 4's Swap example (a Compare deck 3 -> 2 slides after Swap) was not re-measured under
  the later-of-two rule — UNVERIFIED.
