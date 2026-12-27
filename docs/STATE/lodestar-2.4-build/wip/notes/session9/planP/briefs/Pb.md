# Brief Pb — THE STUDIO'S PAGES: the models on the deck, the pager, the keys, full screen, print every page (group G4, alone)

Your id: `Pb`. Group G4, ALONE: AFTER G3 (D2p, Px) is carried in. Your worktree `$B/wt/Pb` at G3's carried-in head. Read
`$B/planP/briefs/_COMMON-P.txt` WHOLE (part of this brief), then `$B/planP/P-PLAN.md` b.5, b.6, b.11, b.12, (f). D2p's browser painting
(span, mark, slack run, legend) is IN your head: `web/static/lodestar_slide.js` is NOT yours and does not change — every page is a
layout it already paints (`LSSlide.paint(host, L, …)`).

## You OWN
src: `src/schedule_forensics/web/lodestar_studio.py`, `src/schedule_forensics/web/static/lodestar_studio.js`,
`src/schedule_forensics/web/static/lodestar_studio.css`, `src/schedule_forensics/lodestar/server.py` (ONLY `/api/preview` and what
`/api/state` returns).
tests: NEW `tests/lodestar/test_lodestar_deck_studio.py` (no browser), NEW `tests/lodestar/test_lodestar_deck_browser.py`; and, BY NAME
for a stated reason, any studio test whose pin the deck moves on purpose (P-PLAN f "MOVE ON PURPOSE") — list each, red before the re-pin;
[PB-05] `tests/lodestar/test_lodestar_schedule_words.py`'s `/api/state` half of
`test_a_schedule_slide_that_leaves_tasks_off_names_them_by_unique_id` (Px re-pinned its export half in G3), and every other
`grep -rln left_off tests/lodestar` hit whose studio pin moves.

## IN — anchors by name (QC-3: find each first)
`lodestar_studio.py`: `timeline_model`, `compare_model` (their `onepager_layout(` / `onepager_compare_layout(` calls),
`timeline_sentences` (= `web.onepager.slide_sentences`), `_left_off_notices`, `_left_off_titled`, `_link_notices`, `_layout_blob`,
`studio_state` (the `"layout"` key), `PageModel`, the tour copy; `lodestar_studio.js`: `paintSlide`, `S.layout`, `openFull`,
`closeFull`, `printSlide`, `paintMarks`, the global `keydown` handler, the demo/tour painters; `lodestar_studio.css`: `.ls-slidebox`,
the full-screen box, the `@media print` block ("one page tall"); `server.py`: `/api/preview` (`out = {"page": page, "layout": blob, …}`).

## What you build (P-PLAN b.6)
1. The models read the DECK (`onepager_deck` / `onepager_compare_deck`); the headline through `slide_sentences(…, slides=K,
   lanes=deck_lanes(deck))` [PB-04] (NUMBERS — the lead's model checks this: the deck's distinct swimlanes, never page 1's — L2
   Event/Handoff's view has 6, H's slide says 5); the "left off the slide" notice never appears on the deck path (nothing is left
   off); "Left out" (real reasons) unchanged; "Read with an assumption" reads `deck_notes(deck)` [PT-05]; the link notices read
   `deck_link_notes(deck)` [PT-06] (`_link_notices(…, lay.link_notes)` at lodestar_studio.py L469 / L586 reads one layout today).
2. `/api/state` and `/api/preview`: `"layout"` = page 1 (unchanged meaning), NEW `"pages"` (all K `layout_json` dicts), `"continued"`,
   `"more"`.
3. The stage: one page at a time in `.ls-slidebox`; the pager `#lsPager` (`.ls-pager`): `#lsPagePrev` ("Previous slide"),
   `#lsPageOf` ("Slide k of K", `aria-live="polite"`), `#lsPageNext` ("Next slide") — CREATED by the script only when K ≥ 2, absent
   from the page's HTML [PB-17] (the DOM of a one-page slide is today's: pin; a hidden pager would move the hygiene censuses). Keys ← / → / PageUp / PageDown when focus is not in a field, and in full screen (which shows the current page).
   The current page survives a redraw when it still exists, else the last page. Link picking on the page shown.
4. Print: `#lsPrintPages` holds K SVGs (`.ls-print-page`, `break-after: page`), each with the marks (`paintMarks`) — LAW 1 — the lead's
   model checks this: the marking on EVERY printed sheet. [PB-03] `#lsPrintPages` sits in the NORMAL FLOW when K ≥ 2: today's print
   CSS fixes `.ls-root` and the zone with `overflow:hidden` (lodestar_studio.css L484-498), and K page boxes inside it print as ONE
   sheet while the DOM shows all K (P-build b2_print: `pdf pages 1`, DOM boxes all 3; the normal-flow twin `pdf pages 3`). The K = 1
   one-sheet pins (`test_print_is_the_slide_alone_marked_on_white_on_one_sheet`, the mutation twin) stay.
5. Words [PT-13]: the read-me/tour lines that say "one slide" say what is true (K = 1 unchanged) — by name, "POWERPOINT hands back the
   same slide" (lodestar_studio.py L2654) and "ONE SLIDE · ONE POWERPOINT" (L817).

## Red first
- `test_lodestar_deck_studio.py` (no browser): an over-full schedule (the schedule family's 300-task case) → the model's headline
  says "on K slides" with K = `len(onepager_deck(...).pages)` and counts = the union of pages (NUMBERS); no left-off notice;
  `/api/state` carries `pages` of length K and `layout == pages[0]`; a fitting list → `/api/state` byte-equal to the head's except the
  new keys (`pages` of length 1, `continued`/`more` empty) — red twin: a scratch copy without `pages`.
- `test_lodestar_deck_browser.py` (ONE browser at a time): K = 2 — the pager shows "Slide 1 of 2", → shows page 2 (its items in the
  DOM, page 1's not), ← back, PageDown/PageUp, full screen + →; print media: K `.ls-print-page` each with the marking text top and
  bottom (LAW 1) and nothing clipped (the page-space DOM reader on each) AND THE SHEETS COUNTED: `page.pdf()` gives K sheets on
Letter and on A4 (`_pdf_pages` of test_lodestar_studio_browser.py) [PB-03] — the DOM alone passes while only page 1 prints; K = 1 —
no `#lsPager` in the DOM. Renders: Dark, Bright, High
  contrast, Console + print of the K = 2 case, saved under `$B/scratch/Pb/shots/`; LOOK at 3 (Dark page 1, Bright page 2, print page 2).

## Pins that move (BY NAME, each red first)
Studio tests that pin `/api/state`'s exact key set, the "one page tall" print line, the tour copy "Every change redraws the slide"
(if its words change) — list each in notes. `test_lodestar_pyz.py` lockstep: expected red, "REBUILD NEEDED".

## MUST HOLD
`tests/lodestar/test_lodestar_studio_api.py`, `test_lodestar_studio_browser.py`, `test_lodestar_studio_schedule_controls.py`, `test_lodestar_page_space_browser.py` (D2p's), `test_lodestar_progress_browser.py`
(D2p's), `test_lodestar_schedule_page*.py`, `test_lodestar_page_hygiene*.py`, `tests/lodestar/test_lodestar_server.py`, every
`tests/web/test_onepager*browser*.py` (POLARIS²: untouched), and every file `grep -rln "api/state\|api/preview\|lsSlide\|printSlide\|openFull\|timeline_model\|compare_model" tests` names.

## Mutants (at most 3)
The pager in the DOM at K = 1 (red: the one-page DOM pin); the K print boxes left inside the fixed zone (red: the sheet count, not
the DOM) [PB-03]; the headline's swimlane count from page 1 (red: the NUMBERS test on a deck whose page 2 adds a swimlane).

## Gate
The common gate; your two test files; the must-hold list; `node --check` on `lodestar_studio.js`; the 3.10 probe of
`lodestar_studio.py` and `server.py`. "REBUILD NEEDED".

## Return
The common block, plus: what you SAW in the three looks (one line each), every LAW 1 and NUMBERS line.
