# Brief Px — THE EXPORTS' PAGES: K slides, K PDF pages, the deck actions, a K-slide restore (group G3, beside D2p)

Your id: `Px`. Group G3: AFTER G2 (D2b, D2t, D2c, Pa) is carried in; beside D2p (browser painters + CSS + browser tests) — no file
shared. Your worktree `$B/wt/Px` at G2's carried-in head. Read `$B/planP/briefs/_COMMON-P.txt` WHOLE (part of this brief), then
`$B/planP/P-PLAN.md` b.1, b.5, b.7, b.8, b.11, b.12, (f). D2c's per-slide painting (the span, the done mark, the slack run, the legend
kinds, `LANE_TONE`) is IN your head: you change the CONTAINERS only — never `_Slide`'s item or legend code, with ONE exception
[PT-02]: the alt text's `lane=` (pptx.py L1452 Timeline, L1703 Compare at H — re-find them by name) writes the BARE swimlane name
for a lane listed in `Deck.continued[k]` (by that index — never by stripping the suffix: a real swimlane named "X (continued)"
must survive). Without it a deck whose session part is gone restores a continued part as a NEW swimlane (P-truth t7: `marked lanes
read back : ['Flight Manifests (continued)']`).

## You OWN
src: `src/schedule_forensics/reports/pptx.py`, `src/schedule_forensics/reports/pdf.py`, `src/schedule_forensics/reports/pptx_read.py`
(only if a K-slide read needs it — say why), `src/schedule_forensics/web/onepager_actions.py`, `src/schedule_forensics/lodestar/server.py`
(ONLY its `/export/pptx/…`, `/export/pdf/…` and the One-Pager xlsx routes).
tests: NEW `tests/reports/test_onepager_deck_exports.py`; [PB-05] `tests/lodestar/test_lodestar_schedule_words.py` (ONLY the EXPORT
half of `test_a_schedule_slide_that_leaves_tasks_off_names_them_by_unique_id`: it goes red when the routes switch — re-pin it to K
slides and no left-off names, red first; its `/api/state` half is Pb's in G4) and any other LODESTAR test `grep -rln left_off
tests/lodestar` names whose EXPORT pin your route switch moves (list each, red first).
NOT owned: `test_onepager_painters.py` (D2c's; a pin there that moves = STOP), `test_record_2_2.py`, the studio (Pb), the layout (Pa).

## IN — anchors by name (QC-3: find each first)
`pptx.py`: `_SLIDE_W`, `_SLIDE_H`, `_package` (sldIdLst, content types, rels, `slides/slide1.xml`, the notes part), `_Slide`,
`left_off_text`, `render_onepager_pptx`, `render_onepager_compare_pptx`; `pdf.py`: `PAGE_W`, `PAGE_H`, `_document` (the page tree,
`/Kids`, `/Count`), `_annex`, `render_onepager_pdf`, `render_onepager_compare_pdf`; `pptx_read.py`: `_SLIDE_RE`, `_slide_number`,
`_alt_text`, `read_pptx`; `onepager_actions.py`: `onepager_pptx`, `onepager_pdf`, `compare_pptx`, `compare_pdf`, `onepager_workbook`,
`compare_workbook`, `_left_off_notes`, `_record`, `_facts`, `_compare_facts`, `restore_export`, `attachment`; `server.py`: the four
export lines (`actions.onepager_pptx(st, today, text, NAME, made)` …) and the xlsx loop; Pa's `Deck`, `onepager_deck`,
`onepager_compare_deck`, `deck_json`.

## What you build (P-PLAN b.7, b.12)
1. `render_onepager_deck_pptx(deck, *, marking, source, product, payload, settings, facts)` and the Compare twin: K slides, each the
   page painted by today's per-slide code with the marking and the source line (LAW 1 — the lead's model checks this); the settings
   alt text on slide 1; each item's alt text on the ONE slide that draws it; the session part once; a slide's speaker notes = its
   cross-page links (`link_notes` holding `is on slide`), none otherwise; never a left-off list. K = 1 → the bytes of
   `render_onepager_pptx(deck.pages[0], …)` EXACTLY (F3).
2. `render_onepager_deck_pdf` and the Compare twin: K pages 960 x 540 (`/Count` K + annex), each with marking and source; the annex
   (`_annex`) only for cross-page link notes; the record attachment once. K = 1 → today's bytes exactly.
3. `onepager_actions.deck_pptx`, `deck_pdf`, `compare_deck_pptx`, `compare_deck_pdf`, `deck_workbook`, `compare_deck_workbook` — the
   old actions' signatures and refusals; the workbook's tables UNCHANGED, its Notes without `_left_off_notes` (nothing is left off)
   and with `deck_notes(deck)` where the old read one layout's notes [PT-05]; its "Logic links" table from `deck_links(deck)` and
   `deck_link_notes(deck)` [PT-06] (today `_with_links(ts, links, lay.links, lay.link_notes)`, onepager_actions.py L1230/L1264, reads
   ONE layout). The old actions stay as they are (POLARIS²).
4. `server.py`: LODESTAR's export routes call the deck actions.
5. Restore: a K-slide deck and a K-page PDF restore the SAME session (`restore_export`), and `deck_json` of the restored session
   equals the live one; a K-slide deck with its session part removed restores from its alt text (`pptx_read` over every slide).

## Red first — `tests/reports/test_onepager_deck_exports.py`
- `test_a_fitting_list_exports_the_old_bytes[pptx|pdf|xlsx]` (F3): Excel list AND schedule (each fitting at ≥ 5.0 pt — L1
  Event/Handoff does NOT any more [PB-01]; the real-file probe is L1 Event/Plng Pkg), same session, fixed `prepared`: deck action
  bytes == old action bytes. Red twin: a scratch copy whose deck action always writes a notes part.
- `test_lodestars_routes_export_the_2_4_0_bytes` [PT-07]: `test_record_2_2.py` calls only the OLD actions (grep of the deck names
  and `/export/` there → `0`), so after your switch it cannot see LODESTAR's routes. Import its `_export_session` and
  `EXPORTS_2_4_0` read-only; the deck actions' bytes AND the routes' bytes == `EXPORTS_2_4_0`. Red twin: a deck action that adds a
  notes part.
- `test_a_continued_swimlane_restores_as_one_swimlane_from_alt_text` [PT-02]: a K = 2 deck with a split swimlane, its session part
  removed: the restore has the deck's swimlanes and no "(continued)" one; RED on the code before your one-line change (one swimlane
  more), and a twin whose REAL swimlane is named "X (continued)" keeps that name.
- `test_a_cross_page_link_is_in_the_workbook_once` [PT-06]: a link drawn on page 2 reads "yes" in the Logic links table, a
  cross-page link's note appears once.
- `test_an_overfull_list_is_k_slides[timeline|compare]` — K from `onepager_deck`; `slides/slideN.xml` for N = 1..K, no notes part
  naming a left-off row, every item's alt text exactly once over the deck (no item twice, none missing — from the CASE's rows).
- `test_every_page_carries_the_marking_and_the_source[pptx|pdf]` — LAW 1 — the lead's model checks this: per slide / per page, the
  marking text twice (top and bottom strips as today's one slide) and the source line; red twin: slide 2 without its strip.
- `test_the_pdf_has_k_pages_then_the_link_annex` — `/Count`, page sizes 960 x 540, the annex only when a link crosses pages.
- `test_a_k_slide_deck_restores_the_same_deck` (record path) and `…_from_alt_text` (session part removed).
- `test_the_workbook_of_an_overfull_list_names_nothing_left_off` — its tables equal the old workbook's tables; its Notes table has no
  left-off sentence.
- LAW 1: feed the five marks and the sentinel through a K = 2 deck: no element/attribute made by the data in any slide XML; the
  unselected-field sentinel in no part of the package.

## Pins that move
NONE of the old exporters. `test_record_2_2.py`'s six export digests must hold (they are fitting lists).

## MUST HOLD
`test_record_2_2.py`, `test_onepager_painters.py`, `test_onepager_progress_exports.py` (D2c's), `test_pdf_export.py` (its two
`pdfdetach` reds are environment-only), `test_pptx_roundtrip.py`, `test_deck_fallback_schedule.py`, `tests/web/test_onepager_page.py`, `tests/web/test_onepager_compare_page.py`,
`tests/web/test_onepager_change_log_complete.py`,
`tests/lodestar/test_lodestar_schedule_actions.py`, `tests/lodestar/test_lodestar_server.py`, the 11 non-browser
`tests/web/test_onepager*.py` [PB-06], and every file
`grep -rln "onepager_pptx\|onepager_pdf\|compare_pptx\|compare_pdf\|onepager_workbook\|compare_workbook\|read_pptx\|restore_export" tests` names.

## Mutants (at most 3)
The settings alt text on EVERY slide with a different value on slide 2 (red: the alt-text restore); the record attached per page in
the PDF (red: the one-attachment check); the marking painted on slide 1 only (red: the LAW 1 test).

## Gate
The common gate; your test file; the must-hold list; the 3.10 probe of the two deck renderers on a K = 2 deck. Archive members
changed: `pptx.py`, `pdf.py`, `onepager_actions.py`, `server.py` (and `pptx_read.py` if touched) — "REBUILD NEEDED".

## Return
The common block, plus: the K-slide deck's part list for L2 Handoff (probe), the restore lines, every LAW 1 line.
