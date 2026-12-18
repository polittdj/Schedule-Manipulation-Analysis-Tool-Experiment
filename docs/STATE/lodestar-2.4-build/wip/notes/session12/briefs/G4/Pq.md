AMENDED by $B/planR/LEAD-RULINGS-A178.md (R-27 … R-38) — read it FIRST; where it differs it WINS. Draft at d20f393d.
# Brief Pq (PLAN-R, G4) — POLARIS²'s PAGE on the deck: page 1 in the old blob, every page in a new one, no left-off block

id `Pq` · G4 beside Pb (no shared file: CROSS-STAGE) · after Px · worktree `$B/wt/Pq` at the head the lead names (else STOP) · notes
`$B/notes/Pq.md` · scratch `$B/scratch/Pq/`. Read WHOLE: `_COMMON-R3.txt` (A178 BLOCK wins), `LEAD-RULINGS-A176/A177.md` (R-22, R-25
bite), `LEAD-RULINGS-A178.md` once written (wins), PLAN-R 1.2 / 2 / 3 / 9, P-PLAN b.3 (LINKS), b.5, b.6, b.11, b.12, (f). Drafted on
`$B/scratch/Pq-brief/t` (`git archive d20f393d …`); probes `$B/scratch/Pq-brief/probes/` (`p1_scan.py`, `p2_page.py`→`p2.out`,
`p3_interim.py`→`p3.out`, `mk_proxy.py`→`proxy.diff` on the copy `…/Pq-brief/tm` — a PROXY of this change, not the build). THE TASK:
both POLARIS² page bodies lay out through Pa's DECK (Px already exports it); a list that fits one slide draws H's page; K ≥ 2 puts
page 1 where the script reads it today and every page in a new blob for Pj's pager (G5). NO script, CSS or route changes.

## You OWN
src: `web/onepager.py` — `_onepager_body`, `links_list`, NEW private page-body names; `web/onepager_compare.py` —
`_onepager_compare_body`. NOT yours: both `slide_sentences` (Compare's is the studio's too, typed HELPER), `left_off_notice`,
`LEFT_OFF_LEAD(_TASKS)` (the studio imports them), the seams, `reports/*`, `web/static/*` (Pj), `web/app.py` (FROZEN; not needed —
P2), `web/lodestar_studio.py`, `lodestar/server.py` (Pb).
tests: the PAGE halves of `tests/web/test_onepager_surface_uid.py`, `test_onepager_change_log_complete.py` (their EXPORT lines are
Px's, G3: keep them), `test_onepager_window_page.py`,
`test_onepager_page.py`, `test_onepager_compare_page.py`, `test_onepager_data_date.py`, `tests/web/test_gantt_consistency.py` (no hit:
P5), NEW `tests/web/test_onepager_deck_page.py`. Anything more: `OWNS-CHANGE REQUESTED: <file> because <printed line>` and STOP
that part (two are foreseen: Q-Pq4, Q-Pq3).

## IN — anchors by name (re-find each in YOUR worktree; found at H)
`web/onepager.py`: `_onepager_body` (`lay = onepager_layout(…)`; `slide_sentences(lay, view, doc, win, today, chosen)` — no `slides=`;
`blob = json.dumps(layout_json(lay)).replace("<", "\\u003c")`; `left_off_block(lay)`; `<script id=opData …>`; `links_list(…, lay.links,
lay.link_notes)`; read-me `What you see is the slide: 16:9, …`), `links_list` (`on_slide`, `— not drawn (see below)`, `Logic links not
drawn — {len(notes)} of {len(links)}`, `aria-label="Logic links on this slide"`), `left_off_block` (`id=opLeftOff`; callers: the two
bodies ONLY), `onepager_deck` ("``None`` exactly when :func:`onepager_layout` has nothing to draw"), `window_notice` (unchanged).
`web/onepager_compare.py`: `_onepager_compare_body` (the same shape; blob `#opcData`, NOT `#opData`), `build_compare_deck` (the deck's
call site, `_onepager_compare_deck`). `reports/onepager.py` (read-only): `Deck`, `deck_json` (a DICT `{"pages", "size", "continued",
"more"}`), `deck_lanes`, `deck_links`, `deck_link_notes` ("each once"), `deck_notes` (page 1's first: the K-slides sentence), `slide_of`;
`reports/onepager_compare.py`: `compare_deck_json`, `SUMMARY_COUNTS_ALL`. `web/app.py`: routes `onepager()` / `onepager_compare()`.

## QC-3 — premises EXECUTED at H (each printed line from the planner's run; re-run yours before the first edit)
- P1 import: `…/Pq-brief/t/src/schedule_forensics/__init__.py`.
- P2 app.py passes through (NOT BLOCKING): `4315: return _page(st, "One-Pager Timeline", _onepager_body(st, *_onepager_dates(st)))`,
  `4402: … _onepager_compare_body(st, *_onepager_dates(st)))`; app.py imports from the two modules only `_onepager_body`,
  `onepager_template`, `_onepager_compare_body`. Every byte Pq changes is in its two files.
- P3 WHAT THE PAGE SHOWS AT H, real routes (`p2_page.py` → `p2.out`: `pop.session(case)`, `st.onepager_today = case.today`,
  `TestClient(create_app(st))`; layouts with `*_onepager_dates(st)` — with `prepared=None` the subtitle differs and the compare lies):
  `timeline-008-full-span+links … K 1 page_items [20]` · `blob#opData items 20 == old layout json: True == deck page1 json: True`;
  `compare-039-one-word+links+renames … K 1` · `blob#opcData … True … True`;
  `timeline-005-dense+long-tasks … K 2 page_items [58, 52] sum 110` · `blob#opData items 110 == old layout json: True == deck page1
  json: False` · `opLeftOff in page: False` · `takeaway: 10 swimlanes, 55 milestones and 55 activities on one slide`;
  `timeline-006-many-lanes … K 2 [36, 33]` · `blob#opData items 64` · `Rows left off the slide — 5` · `35 swimlanes … on one slide` ·
  `deck_lanes 38 old lanes drawn 35`; `compare-014-… K 3 [29, 28, 26]` · `blob#opcData items 55` · `Rows left off the slide — 28`;
  `timeline-017-capacity+links K 2` · `links: 2 old drawn 2 old notes 0 | deck drawn 1 deck notes 2` (one link across pages, TWO notes
  — R-25 (4)). (2) THE DATA TODAY: one blob, the OLD slide's `layout_json` (keys incl. `left_off`, `link_notes`, `notes`); nothing else.
  `p1_scan.py` (first 40 each): K ≥ 2 on timeline-005/006/014/017/023/024/032/035, compare-005/006/012/014/017/024/032/035; only
  timeline-006/024 and compare-014 leave rows off at H — the rest draw EVERY row on one slide below 5.0 pt (`label 4.09…`, `3.4`, `4.6`).
- P4 THE PROXY (`proxy.diff`): the twelve POLARIS² non-browser files pristine `313 passed in 46.96s`, proxy `5 failed, 308 passed in
  48.51s` — EXACTLY "Pins that move"; the other ten files green.
- P5 `test_gantt_consistency.py`'s only hit: "a per-column left offset" (`:60`, the Gantt) — holds.
- P6 THE BROWSER FILES under the proxy (Pj's): `test_onepager_browser.py` `4 passed`; `_caption_browser.py` `2 failed, 1 passed`
  (the env-only `[3]` / `[40]`); `_compare_browser.py` `9 passed`; `_links_browser.py` `45 passed`; `_page_space_browser.py` `3 failed,
  39 passed in 290.44s`: `test_the_page_as_painted_keeps_the_slide[compare-dense]` `assert (43 >= 82)`, `[timeline-dense]` `assert
  (58 >= 110)` (line `assert len(layout["items"]) >= len(case.rows) and not layout["left_off"]`), and
  `test_mutation_a_text_inside_a_bar_in_the_lower_ink_is_named[daylight-dense-var(--panel)-5]` `AssertionError: []` (its planted lane is
  not on page 1); pristine `8 passed` / `2 passed`. `assert errors == []` (the line before) HELD: today's `onepager.js` paints page 1 of
  a deck with no page error — PLAN-R 1.2's "a page whose script is not yet paged still draws page 1" SURVIVED.
- P7 `links_list`'s count over the deck (`p3.out`, `timeline-017`): `links_list over deck: Logic links not drawn — 2 of 2 | links 2
  drawn 1` — the count is NOTES, and a cross-slide link carries two.
  The studio counts the same way (`web/lodestar_studio.py:353`: Pb's).
- P8 the interim (`p3.out`, proxy): `timeline-005-dense+long-tasks K 2 #opData items 58 subtitle ends 'ctivities · slide 1 of 2' |
  #opPages: 2 pages`; `takeaway: … on 2 slides`; `'opLeftOff' in page: False`; `assumption[0]: This list needs 2 slides …`;
  `'slide 1 of' in visible text outside blob: False` (only the painted subtitle says it). So in the interim 52 of 110 rows — ALL drawn at H — are drawn
  nowhere on the page; the headline says "on 2 slides", the slide's own subtitle "slide 1 of 2", nothing says only slide 1 is shown.
  `compare-014 … K 3 #opcData items 29` (of 83). K = 1 (`timeline-008`): `#opPages: None`, no header (all 3 links drawn).
- P9 the words census (`tests/lodestar/test_lodestar_schedule_words.py`, Pb's) types every qualname of both modules whose literals hold
  a sheet stem (`_STEM`: `rows?`, `column`, `sheets?`, `usable`, `skipped`, …): TABLE has `web.onepager.left_off_block`, `_onepager_body`,
  `_onepager_compare_body` (POLARIS) and Compare's `slide_sentences` (HELPER); its test asserts "carries a sheet word and is not typed"
  AND "typed, and carries no sheet word any more" — deleting `left_off_block`, or a new name with a stem word, reds Pb's file (Q-Pq3).
- P10 Compare's `slide_sentences`: no slide count in its head; "On this slide {today_words}" is true of every slide; shared with the
  studio (`lodestar_studio.py:543`). Unchanged: "headline K" is the Timeline's only.

## What you build (draw nothing yourself: every number is the deck's; the page only places it)
1. TIMELINE BODY. `deck = onepager_deck(st, today, prepared)`; `lay = deck.pages[0]` (the `None` paths as now: prove `deck is None` ⇔
   `onepager_layout(...) is None` on the empty / window-empty / loaded sessions). `#opData` = `layout_json(deck.pages[0])`. K ≥ 2 ONLY,
   right after it: `<script id=opPages type="application/json">` + `json.dumps(deck_json(deck))`, the SAME `<` escape; K = 1: no new
   element (H's DOM — PB-17's rule). Names: Q-Pq5.
2. COMPARE BODY. The same with `onepager_compare_deck`, `#opcData` = `compare_layout_json(deck.pages[0])`, `#opcPages` =
   `compare_deck_json(deck)`.
3. THE LEFT-OFF BLOCK GONE (both): no `left_off_block` call; "Read with an assumption" = `deck_notes(deck)` (+ `doc.layout_note`,
   `doc.notes` — Compare `+ cdoc.notes` — as now). A deck page never carries a left-off name (Px q1), so `opLeftOff` and "Rows left
   off the slide" never appear; the WINDOW notice (`window_notice`, a real reason) and "Rows skipped" are unchanged.
4. HEADLINE K (Timeline, NUMBERS): `slide_sentences(lay, view, doc, win, today, chosen, slides=len(deck.pages),
   lanes=deck_lanes(deck))` — "… on K slides …", "⤓ POWERPOINT exports the K slides" (Pa's words). K = 1: the string must equal H's —
   prove `deck_lanes(deck) == len(onepager_layout(...).lanes)` on every K = 1 case you test (Pa's "prove it"); a difference is a
   finding, STOP. Compare's sentences unchanged (P10).
5. LINKS OVER THE DECK (both): `links_list(…, deck_links(deck), deck_link_notes(deck))`. Q-Pq2 DEFAULT: the header counts LINKS not
   drawn — `sum(1 for ln in links if (ln.pred, ln.succ, ln.kind) not in on_slide)` — not notes (P7: one cross-slide link, two notes);
   every note still listed once. At K = 1 the count equals H's (one note per undrawn link — `test_onepager_links_page.py:513` `1 of 2`
   holds under the proxy). `aria-label` "Logic links on this slide" only at K = 1; K ≥ 2 "Logic links on these slides" (a new
   `slides` keyword on `links_list`, default 1). NUMBERS.
6. THE READ-ME at K ≥ 2 (both): "What you see is the slide:" → "What you see is one slide of the K:" (true now and after Pj's pager;
   K = 1 unchanged, byte for byte).
7. THE INTERIM (Q-Pq1 DEFAULT): at K ≥ 2 ONLY a status notice of its own, `<div class="notice ok" role=status id=opDeckNote>` /
   `id=opcDeckNote`, from ONE constant (e.g. `DECK_PAGE_NOTE = "This page draws slide 1 of {k}. ⤓ POWERPOINT holds all {k} slides,
   and ▦ DATA lists every item."`) — no `_STEM` word (P9: "item", never "row" / "sheet"), counts only. Pj's script REMOVES it when it
   builds the pager (Pj's brief must say so); no G5 edit of `web/onepager.py` is then needed (Pj owns none of it). NUMBERS / LAW 1.
8. ▦ DATA, change log, summary table, links form, exports: UNCHANGED. 9. R-22: Excel lists only, no shading here. R-25: the exports
   already write K slides; after Pq page and exports agree. L-8: one 5.0-pt floor.

## Red first — NEW `tests/web/test_onepager_deck_page.py` (each SEEN red by name on a `git archive` of the head; fixtures read-only:
## `page_space_population`; `create_app(st)` + `TestClient`, `st.onepager_today = case.today`; counts from the CASE's rows)
- `test_a_list_that_fits_one_slide_draws_the_page_it_drew[timeline|compare]` — `timeline-008-…` (K 1, 3 links), `compare-039-…` (K 1,
  4 links), every 20th K = 1 F2 case (print the count): blob == `layout_json(onepager_layout(st, *dates))`; no `opPages` / `opDeckNote`;
  headline, read-me, link listing == H's (literals from the H run). Green at H by design; twin M2.
- `test_a_k_slide_list_carries_every_page[timeline|compare]` — `timeline-005-dense+long-tasks` (K 2: 58 + 52), `compare-014-…` (K 3:
  29 + 28 + 26): `#opData` == page 1 of `#opPages`; `#opPages["pages"]` has K entries; the union of their items' (lane bare, name) ==
  the case's rows (110 / 83, from `pop.expect`), each ONCE; every later page's subtitle ends `slide_of(k, K)`. RED at H: no `opPages`.
- `test_nothing_is_left_off_the_page[timeline|compare]` — `timeline-006-many-lanes`, `compare-014-…` and `_capacity_rows(130)`: no
  `opLeftOff`, no "Rows left off the slide", no "left off the slide" outside the window notice; the K-slides sentence once under "Read
  with an assumption". RED at H (`Rows left off the slide — 5` / `— 28`).
- `test_the_headline_counts_the_deck` (NUMBERS) — `timeline-006-many-lanes`: "{L} swimlanes, {M} milestones and {A} activities on 2
  slides" with L = distinct bare swimlanes of the CASE's rows (38 by P3; computed by the test from `case.rows`), M + A = 69; "exports the
  2 slides". RED at H (`35 swimlanes … on one slide`).
- `test_the_link_listing_reads_the_deck` (NUMBERS) — `timeline-017-capacity+links`: the link drawn on page 1 is unmarked; the
  cross-slide one is marked "— not drawn (see below)" ONCE; the header reads "Logic links not drawn — 1 of 2"; both "is on slide" notes
  listed, each once. RED at H (H draws both: no header). Twin: M3.
- `test_a_k_slide_page_says_it_draws_slide_one[timeline|compare]` — `#opDeckNote` text == the constant at K, absent at K = 1; the
  read-me reads "one slide of the K". RED at H.
- `test_law_1_the_pages_blob_is_text` — a K ≥ 2 list with MARKS (`Area & "Team" <b>'s`) in a page-2 task and its swimlane: no `<b>`
  from the data in the HTML, no `b` element (`html.parser`), `#opPages` gives the names back whole. Twin: M5.
## Pins that move (RED FIRST by name in the PROXY — P4; reason "the page lays out the deck: nothing is left off for space")
- `test_onepager_surface_uid.py::test_rows_a_full_slide_leaves_off_are_named_in_a_warning_of_their_own` — PAGE lines (`lay.left_off
  >= 5`, the `opLeftOff` notice, the assumption check) → no notice; 130 rows once over `#opPages`; ▦ DATA 130. Rename if its name lies.
- `…::test_the_compare_page_names_its_left_off_rows_too` — PAGE lines (`<b>Rows left off the slide — {n}</b>`, `<li>Flight · Row
  129 — unchanged` once): → no left-off notice; "Row 129" once over the pages.
- `…::test_mutation_without_the_notice_the_left_off_rows_are_filed_as_an_assumption` — its patch (`page_timeline.left_off_block`)
  goes INERT (proxy: `assert False`): re-aim to the deck — patch the page to read `onepager_layout` (the OLD slide) and assert the
  same reads NAME it (`opLeftOff` back / items < 130). Never delete it.
- `test_onepager_change_log_complete.py::test_over_capacity_every_surface_states_the_same_counts_and_the_same_worst_slip` — PAGE
  lines (`0 < len(lay["left_off"]) < 150` — proxy `assert 0 < 0`; `worst not in drawn`; the `opLeftOff` warning holding
  `SUMMARY_COUNTS_ALL`): → K ≥ 2, each worst slip DRAWN on some page, the boxes' counts unchanged (75); `SUMMARY_COUNTS_ALL` on the
  page: count 0 (Q-Pq6). Px's Notes/pptx lines stay.
- `…::test_mutation_a_slide_laid_out_without_the_whole_comparison_points_at_nothing` — its `setattr(page_compare,
  "build_compare_layout", …)` goes INERT (proxy: `DID NOT RAISE AssertionError`): re-aim PER CALL SITE to `page_compare.
  build_compare_deck` (the page's deck call site, `_onepager_compare_deck`), red under the mutation again.
- HOLD (proxy green): `test_onepager_page.py` (`:77` K 1), `_window_page`, `_compare_page`, `_data_date`, `test_gantt_consistency`;
  not owned: `test_onepager_links_page.py` (`:513` "1 of 2"), `tests/reports/test_onepager_links_resume.py` (calls `_onepager_body`:
  proxy `29 passed`), `tests/lodestar/test_lodestar_schedule_words.py` (proxy `111 passed`).

## CROSS-STAGE (printed lines force each)
1. Pj (G5) — `tests/web/test_onepager_page_space_browser.py::test_the_page_as_painted_keeps_the_slide[compare-dense]` /
   `[timeline-dense]` and `test_mutation_a_text_inside_a_bar_in_the_lower_ink_is_named[daylight-dense-var(--panel)-5]` go RED with Pq
   (P6) and stay red until Pj — G4's carry-in would carry three reds. Q-Pq4.
2. Pj (G5) — Pj's pager reads `#opPages` / `#opcPages` (Q-Pq5) and removes `#opDeckNote` / `#opcDeckNote` (Q-Pq1); Pj owns no line of
   `web/onepager*.py`, so every server word the pager needs must be written here, true BEFORE and AFTER Pj (build items 6-7).
3. Pb (G4) — the words census (P9): Pq keeps `left_off_block` (dead, still typed) and writes no stem word, so Pb's file does not
   move; deleting it needs one TABLE line of Pb's file (Q-Pq3).
4. Pb (G4) — `web/lodestar_studio.py:353` counts link NOTES, the trap P7 prints; Pb's to fix by the same rule (NUMBERS).
5. web/app.py — NOT needed (P2). Nothing BLOCKING.

## MUST HOLD (planner's guess; PLAN-R 3 decides; one pytest at a time)
The twelve POLARIS² non-browser files ("313 passed" at H); tripwire `tests/reports/test_record_2_2.py` ("22 passed"); `tests/reports/
test_onepager_deck{,_layout,_exports}.py`, `test_onepager_links_resume.py`; `tests/lodestar/test_lodestar_{schedule_words,surface_uid,
change_log_complete,schedule_card}.py`; `tests/web/test_monolith_split_contract.py`; the five POLARIS² browser files one at a time (env-only
`caption …[3]` / `[40]`; the three `dense` reds of CROSS-STAGE 1 EXPECTED until the lead rules); `tests/guards`, `tests/installer` one file
at a time. ARCHIVE: `web/onepager.py` and `web/onepager_compare.py` ARE LODESTAR members (`build_lodestar.py` :64-65; the pyz holds both):
Python 3.10 syntax, the 3.10 std-lib probe of both bodies (`/root/.local/share/uv/python/cpython-3.10-linux-x86_64-gnu/bin/python3.10`),
`test_lodestar_pyz.py` lockstep EXPECTED red — "REBUILD NEEDED" (pyz and wheel). grep `tests/` for every name you change (`opLeftOff`,
`Rows left off`, `left_off_block`, `What you see is the slide`, `Logic links on this slide`, `not drawn (see below)`, `Logic links not drawn`,
`opData`, `opcData`, `_onepager_body`, `_onepager_compare_body`, `links_list`) and run each file that names it.

## Mutants (≤ 5; scratch COPY; each red BY NAME)
M1 `#opData` from `onepager_layout` (the old slide) → `…carries_every_page`, `…nothing_is_left_off…`. M2 `#opPages` written at K = 1 →
`…fits_one_slide_draws_the_page_it_drew`. M3 the header counts notes → `…link_listing_reads_the_deck` ("2 of 2"). M4 `lanes=len(lay.lanes)`
→ `…headline_counts_the_deck`. M5 the pages blob without the `<` escape → `…law_1_the_pages_blob_is_text`.

## Gate
The common gate; no `.js` / `.css` touched (`git diff --stat`: two src files + tests). No render budget (the look: Pj G5, Pe G6).

## NUMBERS — the lead's model checks this
K = `len(deck.pages)` on the page; the headline's L / M / A and "K slides" (L = `deck_lanes`, never page 1's); "Logic links not drawn — N of
M" with N = LINKS not drawn; `#opPages` == `deck_json` / `compare_deck_json`; K = 1 page == H's page; `#opDeckNote`'s K.
## LAW 1 — the lead's model checks this
The new blob carries only what `#opData` already carries per page (drawn items' layout of an Excel list — R-22: no schedule, no unselected
field exists on these pages), escaped as `#opData`; no element or attribute made by the data; the notice states counts only.

## Lead decisions (defaults built)
- Q-Pq1 THE INTERIM (P8): DEFAULT build item 7 (a K ≥ 2 notice, removed by Pj's script). Cost: one constant + one test here, one line +
  one test in Pj. (b) nothing extra: the slide's own subtitle "· slide 1 of K" and the headline "on K slides" are the only cue; cost: e.g.
  52 of `timeline-005`'s 110 rows — ALL drawn today at 4.09 pt — are not drawn on the page and no sentence says only slide 1 is shown.
  (c) keep `#opData` = the OLD slide (and its left-off block) until Pj: no interim regression; cost: contradicts R-25's record and this
  row, and the five page pins move twice (G4 and G5).
- Q-Pq2 the link count = links not drawn (DEFAULT) vs notes (H's; at K ≥ 2 it says "2 of 2" for one link — P7).
- Q-Pq3 `left_off_block`: KEEP (dead, typed — DEFAULT, no edit of Pb's file) vs DELETE + one TABLE line in Pb's file.
- Q-Pq4 the three `dense` page-space pins (Pj's file): DEFAULT grant Pq those two tests' `dense` cases (judge page 1's painted items
  against page 1 of `#opPages`, the union of pages against `case.rows`; the ink mutant planted on a lane page 1 draws), red first by
  name; else three reds ride G4 → G5 (cost: a red carry-in).
- Q-Pq5 blob ids `opPages` / `opcPages` holding the whole `deck_json` (page 1 twice — DEFAULT, one name per program, Pj reads one
  object) vs pages 2..K only.
- Q-Pq6 (a finding for Pa / the lead): per PLAN-R b.4 LP6 a split swimlane's CHANGE SUMMARY counts its rows on OTHER slides too; H
  said so in the left-off warning (`SUMMARY_COUNTS_ALL`), the deck nowhere (Px: "Pa has no deck variant"). UNVERIFIED here: neither
  `compare-035` nor `compare-014` splits a swimlane (`p4_box.py`); the capacity pair of `change_log_complete` will. Pq adds no sentence
  unless ruled.

## RETURN (≤ 300 words; `$B/notes/Pq-RETURN.md` and your answer): the common list + each fixture's K and counts, the K = 1 equality
count, each re-pin before/after, CROSS-STAGE as found, every NUMBERS / LAW 1 line.

## WHAT FELL (older claims false at H)
1. P-PLAN b.9 "POLARIS² keeps the old seam": OVERTURNED (PLAN-R 1.2; R-25). 2. "page 1 stays `#opData`": Compare's is `#opcData`.
3. "headline K" for Compare: no slide count there (P10).
4. `test_gantt_consistency.py`: no page hit (P5). 5. "the left-off block hides the rows": most K ≥ 2 lists leave NOTHING off at H
(P3); the deck moves those rows to pages 2..K, which the page cannot show until Pj (Q-Pq1). 6. `deck_json` "→ str": a DICT.
UNVERIFIED: how a reader takes "one slide of the K" (words — the operator's); every line of Pj's pager.
