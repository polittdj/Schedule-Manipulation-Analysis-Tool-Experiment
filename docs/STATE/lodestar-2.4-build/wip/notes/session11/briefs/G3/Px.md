DRAFT at e3c2e81 before G2 - the attacker re-checks every AFTER-G2 line at the G2 head
# Brief Px (PLAN-R, G3) — THE EXPORTS' PAGES: K slides, K PDF pages, the workbook, a K-slide restore, BOTH programs, OLD action names

id `Px` · G3 (beside D2p; no file shared) · head = G2's carried-in head (the lead names it) · worktree `$B/wt/Px`. Read WHOLE:
`$B/planR/briefs/_COMMON-R2.txt` (A177 BLOCK wins), `$B/planR/LEAD-RULINGS-A176.md`, PLAN-R 1.2 / 2 (Px row) / 3 / 9, `$B/planP/
P-PLAN.md` b.3 (LINKS), b.5, b.7, b.11, `$B/planR/briefs/G2/Pa.md` BUILD 2-7 (the deck you consume), D2c's brief (the painting you
keep). Drafted on `$B/scratch/Px-brief/t` (`git archive e3c2e81`; import printed `…/Px-brief/t/src/schedule_forensics/__init__.py`);
probes `$B/scratch/Px-brief/probes/p1…p8`. THE TASK: no export leaves anything off for space; the six export actions lay out
through Pa's deck and write K slides / K pages / one workbook; at K = 1 every byte is HEAD's. You change CONTAINERS (package, page tree, notes, Notes table), never a page's painting —
ONE exception: the item alt text's swimlane (BUILD 4).

## You OWN
src: `reports/pptx.py`, `reports/pdf.py`, `reports/pptx_read.py` (EXPECTED UNTOUCHED: `_alt_text` reads "every slide part in slide
order", `_slide_number` sorts 2 before 10), `web/onepager_actions.py`, `lodestar/server.py` export routes (EXPECTED UNTOUCHED: lines
919-946 call `actions.onepager_pptx` … `compare_workbook` — the names that become the deck's). tests: NEW
`tests/reports/test_onepager_deck_exports.py`; `tests/lodestar/test_lodestar_schedule_words.py` (pptx / pdf / xlsx surfaces only;
`api state` and page halves: Pb, G4); `tests/reports/test_deck_fallback_schedule.py` (only if the lead rules Q-Px1 "drop"); the
POLARIS² EXPORT lines of `tests/web/test_onepager_surface_uid.py` (workbook Notes of `test_rows_a_full_slide_leaves_off_are_named_in_a_
warning_of_their_own`, `test_the_compare_page_names_its_left_off_rows_too`), `tests/web/test_onepager_change_log_complete.py` (the
`sheets["Notes"]` line of `test_over_capacity_every_surface_states_the_same_counts_and_the_same_worst_slip`),
`tests/web/test_onepager_window_page.py`, `tests/web/test_onepager_page.py` (proxy P7 moves NONE of the last two: edit only on a
printed red). Their PAGE lines: Pq (G4). Else: "OWNS-CHANGE REQUESTED: <file> because <printed line>".
NOT yours: `Deck` / layout (Pa); the per-slide item and legend code (D2c); `test_onepager_painters.py`,
`test_onepager_progress_exports.py` (red = STOP); `test_record_2_2.py`; the studio; `web/app.py` (frozen PRs).

## IN — anchors by name (re-find in YOUR worktree)
`pptx.py`: `_CONTENT_TYPES`, `_PRESENTATION` (`<p:sldId id="256" r:id="rId2"/>`), `_PRESENTATION_REL_PAIRS` ("appending only"),
`_app` (`<Slides>1</Slides>`, a constant), `_package(slide, product, payload, notes)` ("Without either, exactly the sixteen parts"),
`_NOTES_OVERRIDES` / `_NOTES_SLIDE_RELS` / `_SLIDE_NOTES_RELS` (hard-wired to `notesSlide1` / `slide1`), `_Slide`, `_header(s, lay,
x1, settings)`, `_footer`, `_item_descr(carrying, …)`, `left_off_text`, the two renderers (each `return _package(s, product,
payload, left_off_text(lay))`), the alt-text lane writes `lane=lay.lanes[p.lane].name` / `lane_name = lay.lanes[p.lane].name`
(L1452 / L1703 at e3c2e81; AFTER-G2: by name). `pdf.py`: `_document(page, *, …, annex=())` (`/Count` = `1 + len(annex)`; "byte for
byte, the one-page file"), `_annex`, `_ANNEX_HEAD = "Rows left off the slide"`, the two renderers. `onepager_actions.py`: the six
actions, `_left_off_notes`, `_with_links`, `_record`, `_facts`, `_compare_facts(st, lay)` (iterates `lay.items`), `restore_export`,
`_payload_from_deck`, `_from_shapes` (`held = "outside its window, or past what one slide holds"`). `links_table` ("On the slide"). AFTER-G2 (Pa): `Deck(pages, size, continued, more)`, `onepager_deck`,
`onepager_compare_deck`, `deck_links`, `deck_link_notes`, `deck_notes`, `ON_SLIDE_REASON`, `CONTINUED`, `Lane.index` deck-wide,
`continued[k]` = PAGE lane positions; `deck.pages[0] == onepager_layout(st, today, made)` on every K = 1 case you test. AFTER-G2
(D2c): the legend shape named with `PROGRESS_LEGEND`, `LANE_TONE`, the span/mark shapes.

## BUILD
1. THE PACKAGE LEARNS K. `_package(slides, product, payload, notes_per_slide)`: K = 1 writes HEAD's parts byte for byte (with or
   without notes). K ≥ 2: `ppt/slides/slideN.xml` + rels, N = 1..K; one Override per slide after slide1's; sldIds `256 … 256+K-1`;
   slides 2..K's relationships APPENDED after every existing pair (customXml / notesMaster included) so no rId renumbers;
   `docProps/app.xml` `<Slides>K</Slides>` (plan10 b.7). One notes master + theme2 when any slide has notes; `notesSlideN` only for
   a slide with notes, related both ways, its own Override. NUMBERS (K = `len(deck.pages)`, Pa's).
2. THE DECK RENDERERS (NEW, P-PLAN b.12's names): `render_onepager_deck_pptx(deck, *, marking, source, product=PRODUCT,
   payload=None, settings=None, facts=None)`, `render_onepager_compare_deck_pptx`, `render_onepager_deck_pdf(deck, *, marking, source,
   product, payload, made)`, `render_onepager_compare_deck_pdf`. The OLD four keep signature and bytes (`grep -rln render_onepager
   tests | wc -l` → `9` files call them): move each old body into a private per-page painter both call — no painting line changes.
   Every slide/page: both marking strips and the source footer (LAW 1). Slide 1's Title carries the settings record; slides 2..K
   carry item alt text and NO settings record. PDF: pages 2..K and the link annex through `annex=` (P4: HEAD already writes `/Count
   [b'2']` for slide + annex); the record attached once.
3. NOTES AND ANNEX. Slide k's speaker notes = page k's `link_notes` carrying "is on slide" (`ON_SLIDE_REASON`), one paragraph each;
   none otherwise; NEVER `left_off_text` on the deck path. PDF annex only when such notes exist: a new heading constant (default
   `"Logic links between slides"`, the operator's to reword), `deck_link_notes` once each; every annex page carries the marking AND
   the source line (LAW 1; HEAD's left-off annex has no source line — pre-existing, untouched).
4. THE BARE SWIMLANE (PT-02). An item's alt-text `lane` is its swimlane's FIRST part's `Lane.name` (same `Lane.index`, earliest page,
   in no `continued`) — never the drawn "<name> (continued)", never by stripping alone; Compare: ghost and solid shape alike,
   `prior_lane` stays data. Shape NAMES keep the drawn name. AFTER-G2: prove on the population it equals `name[:-len(CONTINUED)]`
   exactly where the position is in `continued[k]`, `name` elsewhere.
5. THE ACTIONS, same signatures and refusals: the four slide actions call `onepager_deck(st, today, made)` /
   `onepager_compare_deck(…)` and the deck renderers; `attachment(deck.pages[0].title, …)`; `_compare_facts` over EVERY page's items.
   Workbooks: tables UNCHANGED; Notes = HEAD's without `_left_off_notes`, plus at K ≥ 2 the K-slides sentence (Pa: page 1's first
   note — AFTER-G2: it starts "This schedule needs" / "This list needs" / "This comparison needs"); "Logic links" =
   `_with_links(ts, links, deck_links(deck), deck_link_notes(deck))` [PT-06]; header "On the slide" UNCHANGED (in `EXPORTS_2_4_0`).
6. `_from_shapes`: Q-Px1 (WHAT FELL 5). DEFAULT UNCHANGED. If the lead rules "drop": `held = "outside its window"`, and
   `_TASKS_OFF` / `_ROWS_OFF` re-pin (P7 turned 10 tests of `test_deck_fallback_schedule.py` red, all through them).
7. RULINGS (A176/A177): the record travels ONCE, unchanged by pages (`grep -c "left_off\|page_size\|slides" session_payload.py`
   → `0`), 12th cell included (L-1.3); L-1 / L-16 per page as D2c paints and Pa's `scene()` decides (Px adds no shading rule); the
   key `PROGRESS_LEGEND` (printed `"Shaded: work done through the Stop date"`) only on slides whose page draws a span; done values in
   tests by hand (L-15a). "One at a time with arrows" is the studio's: every export holds ALL K. Daylight tone: D2t/D2c's. The
   2.4.x-reader finding: NOT yours.
8. POLARIS² follows with no app.py edit: `op_actions.onepager_pptx` / `compare_pptx` / `onepager_workbook` / `compare_workbook` at
   app.py L4378 / L4390 / L4466 / L4478 (printed); `/export/pdf` in app.py: `0`.

## TESTS — NEW `tests/reports/test_onepager_deck_exports.py` (each SEEN red before your edit and by its named twin in a scratch
## copy; fixtures read-only: `test_record_2_2._export_session`, `deck_population`, a 130-row one-swimlane list re-typed from
## `test_onepager_surface_uid._capacity_rows`; print every K)
- `test_a_fitting_deck_exports_the_old_bytes[pptx|pdf|xlsx]` (F3): record_2_2's session (P1: `timeline label_pt 14.0 left_off 0`,
  `compare label_pt 14.0 left_off 0`), every 20th F2 population case, `schedule-30-tasks-3-lanes-0-extras` (P2 `label 11.5
  left_off 0`), boundary `…-3-lanes-6-extras` (`label 5.0`; AFTER-G2: K = 1?): action bytes == the OLD renderer on
  `onepager_layout` with the same source / record / facts. Twin: `<Slides>` = K + 1.
- `test_a_k_slide_deck_is_k_slide_parts_in_order` — the 130-row list and `schedule-120-tasks-3-lanes-6-extras` (P2 old `left_off
  28`): K ≥ 2; `slideN.xml` 1..K, sldIds 256.., each rId → its slide, one Override each, `<Slides>K</Slides>`, no `notesSlide`
  without a cross-slide link.
- `test_every_item_is_described_once_over_the_deck` — each deck item once over all slides' `LODESTAR item:` records; `LODESTAR
  slide:` once, on slide 1. Twin: slide 2 repeats slide 1's items.
- `test_a_continued_swimlane_is_written_bare` [PT-02] — the 130-row deck, session part removed: restored swimlanes `{"Flight"}` (P-truth
  t7, testimony: `['Flight Manifests (continued)']` without the change); twin: a REAL swimlane "Flight (continued)" keeps that name.
- `test_a_k_slide_deck_restores_the_same_deck[pptx|pdf]` (record: `deck_json` restored == live) and
  `test_a_k_slide_deck_restores_from_its_alt_text` (same items by uid / name / lane / dates, no "(continued)" swimlane; `deck_json`
  equality MEASURED, printed — UNVERIFIED, the lead rules).
- `test_every_slide_and_page_carries_the_marking_and_the_source[pptx|pdf]` — LAW 1: per slide "CUI marking (top)" / "(bottom)" with
  the text, and the source footer; per PDF page, annex included. Twin: marking on slide 1 only.
- `test_only_cross_slide_links_reach_the_notes_and_the_annex` — links row 0 → row 128 (the test asserts different pages — teeth)
  and one inside page 1: each end's notes slide names the first with "is on slide"; PDF `/Count` = K + annex pages, annex holds it
  once; nowhere "left off", "Rows left off the slide", "fit one".
- `test_the_workbook_of_a_k_slide_deck` — tables' rows == HEAD's (130); Notes: no left-off sentence, the K-slides sentence once;
  Logic links: page-1 link "yes", the cross-page one "no — see the note below", its note ONCE [PT-06].
- `test_law_1_on_a_k_slide_schedule_deck[timeline|compare]` — `schedule-120-tasks-3-lanes-6-extras`, `schedule-compare-300-tasks` (P2
  old `left_off 132`): every slide XML parses; no raw `<b>` from the data in any part (MARKS escaped); `SENTINEL` (UNSELECTED) in no
  part of the pptx, pdf or xlsx; no item record holds a key beyond HEAD's (no slack, target, extra value). Twin: the field selected.
- `test_the_key_is_on_the_slides_that_shade` — K = 2, the one in-progress task with a Stop on page 2 (Stop by string insertion; its
  part by hand: start, finish, Stop, days, k): the `PROGRESS_LEGEND` shape on slide 2 only (AFTER-G2: D2c's name). Twin: on every slide.
- `test_libreoffice_opens_k_slides` (skip without `soffice`, as `test_pptx_libreoffice_interop.py`): `Pages: K` (P8 on the hand-made
  deck: `Pages: 2`; one slide `Pages: 1`).
PINS THAT MOVE (red first, by name; reason "nothing is left off for space on any export"; proxy P7 = exports with `left_off=[]`,
`legend_note=''`, `_left_off_notes → []`): `test_lodestar_schedule_words.py::test_the_census_sees_the_sheet_words_of_an_excel_session`,
`::test_the_census_reads_inside_the_containers` (`('pptx', 8, 0)` — re-check with real K slides: may hold),
`::test_a_schedule_slide_that_leaves_tasks_off_names_them_by_unique_id` (pptx notes / pdf / xlsx surfaces),
`::test_no_surface_of_a_schedule_session_calls_it_a_list_or_its_tasks_rows` (`LIST_WORDS_LATER`'s `("pdf", "Rows left off the
slide")` goes: never written), `::test_the_left_off_sentences_of_a_schedule_slide_speak_of_tasks[workbook-notes]`,
`::test_an_excel_session_keeps_every_one_of_these_sentences`; web `surface_uid` 2 and `change_log_complete` 1 (above; the
`SUMMARY_COUNTS_ALL` Notes line re-pins to Pa's deck variant if one exists, else to its absence — the lead hears it). Old renderers'
pins, Excel tables: NONE.

## MUTANTS (≤ 6; scratch COPY = `cp -r` of the worktree; each red BY NAME)
1. settings record on EVERY slide, slide 2's another title → `…described_once…` + the alt-text restore. 2. the record per PDF page →
`…restores_the_same_deck[pdf]`. 3. marking on slide 1 only → `…marking_and_the_source[pptx]`. 4. alt-text lane as drawn →
`…written_bare`. 5. bare name by stripping `CONTINUED` everywhere → its "Flight (continued)" twin. 6. workbook links from page 1 alone
→ `test_the_workbook_of_a_k_slide_deck`.

## MUST HOLD (planner's guess; PLAN-R 3 decides; one pytest at a time)
`test_record_2_2.py` ("22 passed"; its six digests are now the DECK actions' K = 1 bytes — P1), `test_onepager_painters.py`,
`test_onepager_progress_exports.py`, `test_pdf_export.py` (two `pdfdetach` env-only), `test_pptx_roundtrip.py`,
`test_pptx_libreoffice_interop.py`, `test_onepager_label_drop.py`, `test_deck_fallback_schedule.py`, `test_session_payload_{schedule,
uid}.py`, `test_onepager_deck.py`, `test_onepager_deck_layout.py`; `tests/lodestar/test_lodestar_{schedule_actions,server,restore_api,
surface_uid,schedule_card,schedule_words}.py` (server green in the WORKTREE only — RA-08); the twelve POLARIS² non-browser files and,
G3 on, the five browser ones one at a time; every file `grep -rln "onepager_pptx\|onepager_pdf\|compare_pptx\|compare_pdf\|
_workbook\|read_pptx\|restore_export\|render_onepager\|left_off_text\|_package" tests` names. Lockstep `test_lodestar_pyz.py`:
EXPECTED red — "REBUILD NEEDED". Gate: the common gate; the 3.10 std-lib probe of the four deck renderers on a K = 2 deck; THE
RELEASED-READER RUN (PLAN-R 3): a K-slide Excel-list deck and PDF of THIS writer, with and without the session part, read and
restored by 2.2.2 (`git -C $M show 92d64277:lodestar/LODESTAR.pyz`, printed `VERSION = "2.2.2"`) and 2.4.0 (`bb33bd23:…`, `2.4.0`)
under 3.10 `-I`. On a HAND-MADE 2-slide deck (P3, items 3-4 on slide 2 only): `92d64277.pyz deck2_noxml.pptx payload False …
items 4 … restored items 4` (and with the part; the same on `bb33bd23.pyz`); P4 a 2-page PDF: `… 69 item(s)` on both. A SCHEDULE deck
is refused by design (P5: `the record is format 4; this program reads formats 1 and 2`) — print it.

## NUMBERS and LAW 1 lines for stage E (each with its proving line in your RETURN)
NUMBERS: `<Slides>K</Slides>`, sldIdLst, PDF `/Count` = K (+ annex), K = `len(deck.pages)`; the workbook's K-slides sentence;
"slide k of K" on every slide (Pa's subtitle); the F3 byte equalities. LAW 1: marking + source on every slide, PDF and annex page;
item alt text once per drawn item, BARE swimlane; settings once; an unselected field's sentinel in no part of pptx / pdf / xlsx; no
element or attribute made by the data; no slack in alt text; cross-slide link notes name drawn tasks only.

## RETURN (≤ 300 words, `$B/notes/Px-RETURN.md` and as your answer)
The common list, plus: K and part lists of the two K ≥ 2 fixtures; restore lines (`deck_json` equal or not); released-reader and
LibreOffice lines; pins moved; Q-Px1 as built; each AFTER-G2 premise as printed; `OWNS-CHANGE REQUESTED` lines.

## WHAT FELL (claims of the older briefs false at e3c2e81 or overridden)
1. planP-Px items 3-4 (NEW `deck_*` actions; old ones kept for POLARIS²; routes switched): OVERRIDDEN — the OLD names become the
   deck's for both programs; server.py and app.py unedited (call sites above).
2. PT-07's routes test: FELL — no route switch; record_2_2 calls the routes' actions, so `EXPORTS_2_4_0` IS the deck's K = 1 bytes.
3. Pa WHAT FELL 6 ("`render_onepager_deck_*` GONE"): only the action twins are; 9 test files call the one-`Layout` renderers, so
   the four deck renderers are NEW — the lead confirms the names.
4. planP-Px "bare name by `Deck.continued[k]`": made exact — the first part's `Lane.name` by `Lane.index` (Pa, AFTER-G2).
5. plan10 b.6 / PLAN-R 2's Px row ("`_from_shapes` 'past what one slide holds' gone"): REFUTED as a blanket — a deck that lost its
   record may be a RELEASED crowded deck (2.4.0 left rows off) and the settings cannot tell: P6 printed keys `['links', 'marking',
   'page', 'program', 'sources', 'title', 'today', 'window']`; `program` is the generator's name (LODESTAR's `NAME = "LODESTAR"`,
   `lodestar_shell.py`), no version. Q-Px1 to the lead; DEFAULT keep.
6. plan10 b.7 "NO annex in the paged path": overridden (PLAN-R 1.2: planP b.7, an annex for cross-slide link notes only).
7. planP-Px "pptx.py L1452 / L1703": true at e3c2e81; D2c edits the file in G2 — by name only.
8. "export halves move in surface_uid, change_log_complete, window_page, page": proxy P7 (`$B/scratch/Px-brief/tm`,
   `probes/p7_proxy.diff`) → `window_page 11 passed`, `page 10 passed`, `gantt_consistency 16 passed`, `surface_uid 2 failed`,
   `change_log_complete 1 failed`; `schedule_words 6 failed, 104 passed`, `deck_fallback 10 failed` (via `held` only), lodestar
   `surface_uid 26`, `schedule_actions 44`, `record_2_2 22` passed. No K slides in the proxy: re-run on the build.
9. planP-Px "schedule_words: ONLY the export half of `test_a_schedule_slide_that_leaves…`": SIX tests move (named above).
10. "released readers' RESTORE of a K-slide deck UNVERIFIED" (plan10, JUDGE-P): EXECUTED on hand-made decks (P3, P4); THIS
    writer's deck: your run. 11. planP's `$B/scratch/P-plan/x/L1.xml` / `L2.xml`: GONE (committed goldens, probes only).
12. PLAN-R 1.1's witness values: SUPERSEDED (A177).
UNVERIFIED: each fixture's K (AFTER-G2); `deck_json` after an alt-text restore; Pa's K-slides words; D2c's legend shape name.


## LEAD AMENDMENTS (A177, 2026-12-07) — LEAD-RULINGS-A177.md R-21 to R-25 WIN over every line above. Head = 52435142 (G2 pushed); worktree $B/wt/Px.
