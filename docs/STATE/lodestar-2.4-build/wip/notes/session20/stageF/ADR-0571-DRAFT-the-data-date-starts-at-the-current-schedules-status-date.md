# ADR-0571 — The data date starts at the drawn schedule's status date (on Compare, the CURRENT's): a date the analyst types wins on both pages, the computer's date stands where a file has none, and a CURRENT earlier than its PRIOR is always called out (lane DD)

> DRAFT by STAGE-F-DRAFT, 2026-12-18. Number: after lanes P and R (see ADR-0569's draft note). DD is carried (9ac9c8b,
> pushed 05:45Z, R-193); CI on 9ac9c8b is {{read off the check-runs API}}.

**Status:** Accepted · **Date:** 2026-12-18 · **Amends:** ADR-0541 §1 ("`onepager_today` is the operator's data date
… `None` the computer's date" — `None` now means "the drawn schedule's status date, else the computer's date") ·
**Rulings:** R-84 (3), R-88 (L1-L9), R-178 (the operator's answers), R-180 (DD-v3 §10 Q1-Q11; F1, F3-F10), R-186, R-187,
R-189, R-191, R-192, R-193 · **Version:** LODESTAR {{LODESTAR_VERSION}} / package {{PKG_VERSION}}

## Context

The operator, R-84 (3): "3 yes - and if comparing files I want you to use the most recent version". Before this lane the
data date defaulted to the computer's date although a schedule stores MS Project's own red line (`<StatusDate>`): the
operator's Large Test File stores 2025-02-07, so no line was drawn where MS Project draws it until the analyst typed one
(R-91 probe (ii)). The data-date line, its legend entry, the subtitle's "data date X" and the takeaway are read as facts:
a NUMBERS line (LAW 2).

The operator's answers to the lead's questions, verbatim (R-178, typed ~13:05Z 2026-12-17): "1. Yes  2. Yes - but leave
the ability for the user to adjust it.  3. The current status date should never be earlier than the priors but if it is
then alert the user.  4. I don't understand your question. Go with YES for now but we may end up changing this later.
5. YES  6. Do whatever the best practice would tell you to do in a situation like this."
So: (1) the CURRENT slot's status date (Swap moves it); (2) today's date when a file has none — AND the analyst can always
adjust: a typed date wins over the status date and the clock on both pages; (3) the reversed-roles alert stays,
unconditionally (R-180 F1: it must show under a typed date too); (4) the F-1 words (the `unrecorded` basis) are kept
PROVISIONALLY — the operator did not understand the question; stage F's hand-off re-asks it in plainer words with a
screenshot.

## Decision (DESIGN-DD-v3 §0, as ruled and built)

1. `OnePagerDoc.status_date` (last field, `None` default, `repr=False`) = the schedule's StatusDate, its calendar date
   (never +1; a 00:00 or 07:00 stamp is its own day), set ONLY by `lodestar_schedule.document` and
   `session_payload.schedule_from_record` (an AST census test holds that).
2. A page's data date = the analyst's typed date, else the status date of the document THAT PAGE DRAWS (Timeline: its
   list; Compare: CURRENT), else the computer's date. One typed setting for both pages; a per-page default.
3. The basis has four values: `chosen`, `status`, `clock`, and `unrecorded` — the computer's date over a RESTORED list
   whose export did not record a status date, said where it bites (W1u / W4u / W7u).
4. The record carries `status_date` ONLY for the drawn slot, ONLY while nothing is typed, ONLY on a derived list; the
   Title's `status` key is copied from it; read by R-94's `_iso` (yyyy-mm-dd) or refused by name.
5. The reversed-roles alert (W6) shows whenever the CURRENT's status date is earlier than the PRIOR's — typed or not (the
   words then drop "The data date follows the CURRENT schedule"); never on the slide; never in an export.
6. An Excel list, POLARIS² and every session without a status-bearing document: byte-identical (the studio state gains
   `dataDateStatus` only while the page's document carries one).
7. Words (all default): W1, W1u, W2 (takeaway), W3 (the clear control "File's status date" / palette "Use the file's
   status date"), W4 / W4u (clear), W6 (alert), W7 / W7u / W7c (Swap), W8 (restore — as ruled at R-189 E8), W9 (launch
   tile), W10 (tour). The slide gets NO new words.
8. The census instrument is COMMITTED (`session20/dd-instr/census_dd.py.txt`, its two outputs beside it) with the clock
   pinned at 2026-12-12 and "shaded" defined in its docstring (R-180 F4; R-189 (2): lost twice before).

## What was measured (figures as the returns print them)

| Agent | Model | What |
| --- | --- | --- |
| DD-B (builder) | Opus | witnesses `40 passed`; pristine src + the build's tests `37 failed, 3 passed` (the 3 = guards); every mutant of DD-v3 §7 + MF1 / MF1b / MT1 / MT2 / MT8 red by name; census AFTER `{'files': 72, 'read': 72, 'status': 67, 'seam_eq_status': 67, 'differ': 0, 'shaded_clock': 10375, 'named_clock': 274, 'shaded_default': 10375, 'named_default': 274, 'K_moves': [Hard_File.mpp 2->1, golden Hard_File 2->1]}`, identical to pristine f197e16 with the status date TYPED (all 72 lines); archive as a program 3.10 == 3.13 DIGEST 45e42e4c…; POLARIS²'s guards green unedited |
| DD-V1 (first verifier) | **Fable** (ADR-0564 met) | 0 PRODUCT; independent oracle (ElementTree `<StatusDate>`) vs what the product DRAWS: 72 / 72 state, legend, record, Compare; R-178 probe 108 checks 0 failed; LAW 1 differential byte-identical; 8 TEETH (V4 first), 2 TEXT, 5 NOTES (R-186) |
| DD-FIX1 | Sonnet | every DD-V1 survivor red by name (tests only) (R-189) |
| DD-FIX2 / DD-RV1 | Opus / Opus | E8 words (AST-proved words only); census rewritten, clock pinned, DD-B's NUMBERS line reproduced EXACTLY 72/72/67/67/0/10375/274; RV1 0 PRODUCT, 0 TEETH (R-191) |
| DD-V2 (second verifier) | **Fable** | 0 PRODUCT; 72 files: drawn date vs ElementTree's StatusDate `{'files': 72, 'with_status': 67, 'none': 5, 'alerts_expected': 3, 'alerts_seen': 3}`; 576 restores 0 bad, 432 re-exports byte-identical; the committed census reproduced on T and pristine (DIGEST 3b43c04825fb6117…); R-178 92 checks 0 bad (also on the archive under python3.10 -I); random walk 3 x 300 ops BAD 0; LAW 1 differential 3.10 == 3.13; T-1 … T-4, TEXT-1 (R-192) |
| DD-FIX3 / DD-RV2 | Sonnet / Opus | 11 witnesses; X1, X2, X4a, X4b, X14, X15, Z2a each red by name; `73 passed`; DD-V2's surviving list EMPTY (R-192) |
| Lead (carry-in 9ac9c8b) | — | `git apply -3` clean, 18 files; two onepager.py docstrings fixed (DDV1-X1, comment-only); local gate statics clean, 918 passed, 2 skipped (a first run spoiled by the lead's own `git reset` under it, re-run on a settled tree); pyz 1,988,875 B / 60 members (tree) (R-192, R-193) |
| R34-V1 (on R3 + R4's tree) | Fable | DD's committed census on 0b4dac7 + R3 + R4: `diff` against the committed census_dd-T.txt EMPTY; `test_lodestar_status_date.py` 73 passed (R34-V1 §7) |

## What fell (QC-3)

- **"A data date at the status date moves which bars are shaded and named"** (ATTACK-DD2 3 (a)) FELL: 10,375 shaded /
  274 named under the clock AND the default, file by file. What DD moves is the LINE, its legend date, the subtitle and —
  through the axis — the slide count K (exactly two files: Hard_File.mpp and the golden Hard_File, 2 -> 1).
- **"The data date needs no bound"** (DD-v3 F-8) FELL for DD alone: 35 route 500s + an entry 500 and /api/today 500 at
  9999-03-01 (DDR-A, R-180) — closed by R3 + R4's bound (ADR-0570), not by this lane.
- **The typed-date guard on the alert** (`st.onepager_today is None`) FELL to the operator's answer 3 (R-180 F1, PRODUCT):
  dropped; the alert shows under a typed date with the clause removed.
- **R-189's ruled equivalence "the xlsx draws no data date — byte-identical under V4"** FELL to DD-V2 T-1: the workbook
  is built from the deck laid out at the data date, and its Notes sheet states the slide count, which moves with the date
  (Hard_File K=1 at 2026-07-07, K=2 at 2026-12-12; on 6 of 12 ordered Compare pairs). The product was right; the lead's
  ruling and one docstring were wrong (R-192). Witnessed by DD-FIX3.
- **"Census figures 8,688 vs 10,375"** — not a fall of the product: two instruments (DD-F2's vs DDR-A's) counted
  "shaded" differently; the committed instrument defines it (R-180 F4).
- **The census instrument survived its own loss only on the third writing** (R-189 (2)): never committed twice; now
  `*.py.txt` with its outputs.
- Survived: A1 (the reader's status_date is the file's own), A3 (POLARIS² never holds one; T8 AST guard), A4 (one LODESTAR
  clock), A5 (the stamp's date part — 00:00 / 23:59:59 / 07:00 now witnessed by DD-FIX3), A6 (typed geometry == default
  geometry, 72 of 72).

## DISCLOSED LIMITS (accepted and disclosed)

1. **R-180 F6 — no alert after a restore**: an export records only the drawn slot's status date, never the PRIOR's, so
   after a restore the reversed-roles warning cannot show (README :62-66, tree).
2. **R-180 F7 — restoring a nothing-typed export clears a typed date on both pages** (pre-existing rule; the restore
   toast says so) (DD-V2 N-2).
3. **R-180 F8 — on a page whose file has a status date, the only way back to today's date is to TYPE it**, and it then
   stays at that date (README :20-22, tree). A possible operator question.
4. **DD-V2 N-1 — a deck's slide count is a function of the data date**: Swap or a typed date can change it (Compare 3 ->
   2 slides after Swap; Timeline Hard_File 1 -> 2 at a typed 2026-12-12); the workbook's Notes follow their deck.
5. **DD-V2 N-3 — a status date outside the plotted window is not drawn**, and the page says so; the legend still names it.
6. **`unrecorded`** — a restored list whose export recorded no status date draws the computer's date and says so ("Load the
   schedule itself to use it").
7. **The F-1 words are provisional** (R-178 answer 4): the operator is re-asked in plain words with a screenshot.
8. The near-edge year-9999 class (DD-V2 N-4) is closed only with R3 + R4 (ADR-0570).

## Default words, the operator's to change

W1 "… the data date is 2025-02-07 (the file's status date)"; W1u "… (the computer's date: the restored file does not
record this schedule's status date)"; W2 "On this slide the data date is … (the CURRENT schedule's status date)."; W3
"File's status date" / "Use the file's status date"; W4 / W4u (clear); W6 "The CURRENT schedule's status date (…) is
earlier than the PRIOR's (…). The data date follows the CURRENT schedule — Swap if the roles are reversed." (heading
"Status dates"); W7 / W7u / W7c (Swap); **W8 as ruled at R-189 (E8)**: "No data date was set in the export: each page
draws its schedule's status date, or the computer's date when its schedule has none (this page: <date | the computer's
date>)." (tree: session_payload.py :1440); W9 the launch tile ("2025-02-07 · file status date", "Timeline … · Compare …",
"… · set by you", "… · computer date"); W10 the tour's `datadate` entry.

## POLARIS behaviour changes

None measured. DD edits shared modules (`reports/onepager.py`, `reports/session_payload.py`, `web/onepager.py`,
`web/onepager_actions.py`, `web/onepager_common.py`, `web/onepager_compare.py`), but POLARIS² never holds a status date:
POLARIS²'s data-date / dd-line / deck / compare guards green UNEDITED (DD-B: data_date 7, source 61, page 10,
compare_page 18, dd_line_ledger 36, dd_line_render 4, deck_page 19, matching_notice 18, change_log_complete 12) and
`test_polaris_reaches_none_of_the_data_date_seam` (AST). `docs/DESIGN-SYSTEM.md` :234's data-date sentence made true for
LODESTAR.

## Consequences

- Moved pins P1-P4 (deck_exports, session_payload_schedule, onepager_schedule_model, pptx_libreoffice_interop), each by
  name with the old line in a comment.
- `lodestar/README.md` :14-22, :30-34, :62-66, :105-106 carry the rule, Swap, the alert, F6 and F8 (tree).
- Stage E backlog: STAGE-E-BACKLOG.md DD-1 … DD-5.

## UNVERIFIED

- For a .mpp the oracle is the vendored converter's MSPDI (no second .mpp reader exists in the container).
- The print sheet with lane P joined (DD-V2 p14 printed DD's tree alone); Windows; the operator's files (their test).
