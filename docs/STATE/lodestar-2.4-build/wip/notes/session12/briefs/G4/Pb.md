AMENDED by $B/planR/LEAD-RULINGS-A178.md (R-27 … R-38) — read it FIRST; where it differs it WINS. Draft at d20f393d.
# Brief Pb (PLAN-R, G4) — THE LODESTAR STUDIO ON THE DECK: pager, keys, full screen, print every page, /api/state pages, headline K

id `Pb` · G4 beside Pq (CROSS-STAGE) · after Px, D2p (at H = `d20f393d`) · worktree `$B/wt/Pb` at the lead's head (else STOP) ·
notes `$B/notes/Pb.md` · scratch `$B/scratch/Pb/`. Read WHOLE: `_COMMON-R3.txt` (A178 BLOCK wins), LEAD-RULINGS
A176, A177 (R-1…R-26), A178 once written (WINS); PLAN-R 1.2/2/3/5/9; P-PLAN b.5, b.6, b.11, b.12, (f); DESIGN-SYSTEM + `ui-change` DoD. Drafted on `$B/scratch/
Pb-brief/t` (`git archive d20f393d`; import printed `…/Pb-brief/t/src/schedule_forensics/__init__.py`); probes `$B/scratch/Pb-brief/
probes/` (`cd <tree> && PYTHONPATH=$PWD/src:$PWD/tests python -u <p>`); a Python-only PROXY of BUILD 1-3 (an
instrument, not the product): `$B/scratch/Pb-brief/proxy` (`probes/proxy_edit.py`). TASK (operator Q2, 2026-12-06: "One
at a time, arrows"): the studio shows the DECK a page at a time; nothing is "left off the slide"; print gives each page a marked sheet.
`lodestar_slide.js` (D2p's painter) does NOT change (P5).

## You OWN
src: `web/lodestar_studio.py`, `web/static/lodestar_studio.js`, `web/static/lodestar_studio.css`, `lodestar/server.py` (`_preview`
only; `/api/state` is `studio_state`'s). tests: NEW `tests/lodestar/test_lodestar_deck_studio.py`, NEW `tests/lodestar/test_lodestar_
deck_browser.py`; BY NAME the page/studio halves in `tests/lodestar/test_lodestar_{surface_uid,schedule_card,schedule_page,
schedule_words}.py` listed in PINS; `test_lodestar_{change_log_complete,studio_api,studio_browser}.py` (proxy: no pin moves — edit only
on a printed red). Anything else: `OWNS-CHANGE REQUESTED: <file> because <printed line>` and STOP that part.
NOT yours: `lodestar_slide.js`, `web/onepager*.py`, `reports/*`, `web/app.py` (FROZEN, not needed), the oracles / populations,
D2p's browser files, `test_record_2_2.py`.

## IN — anchors by name (re-find each in YOUR worktree)
`lodestar_studio.py`: `PageModel` (ends `cards`), `timeline_model` (`lay = onepager_layout(st, today, made)`, `timeline_sentences(lay,
view, doc, win, today, chosen)`, `_left_off_notices` + `_left_off_titled`, `_link_notices(…, lay.link_notes)`, HUD `"SWIMLANES",
str(len(lay.lanes))`), `compare_model` (same; `compare_sentences` has NO slide count — unchanged, Pq P10), `_link_notices` (title `f"Logic links not
drawn — {len(notes)} of {len(links)}"`), `_layout_blob`, `_panel` (`#lsSlideBox.ls-print-zone`, two `.ls-print-mark`, `#lsSlide`),
`_links_section` (`drawn = … model.layout.links`), `studio_state` (`"layout": _layout_blob(model)`, `drawn = … lay.links`,
`scrub_range(lay, today)`), `studio_page` (pops `regions`), `TOUR` ("export": "POWERPOINT hands back the same slide …"),
`list_to_slide` ("ONE SLIDE · ONE POWERPOINT"). `server.py`: `_preview` (`out = {"page": page, "layout": blob, "dataDate": …}`).
`lodestar_studio.js`: `apply`, `paintSlide(reveal, layout)`, `paintMarks` (fills EVERY `.ls-print-mark`), `openFull` (paints `S.layout`),
`printSlide`, the global `keydown` (`typing` return; Escape order), `previewToday` / `preview()` (paint `res.data.layout`), `runDemo`
(`S.layout`), `window.LSStudio`. CSS: `.ls-slidebox`, `.ls-print-mark{display:none}`, `@page{size:landscape;margin:.4in}`, `@media
print` (`body.ls-app .ls-root{position:fixed;…}`, `body.ls-app *{visibility:hidden}`, `.ls-print-zone{position:fixed;inset:0;…}`). Deck (Pa, at H): `web.onepager.onepager_deck`, `web.onepager_compare.onepager_compare_deck`, `reports.onepager.
Deck`, `deck_lanes`, `deck_links`, `deck_link_notes`, `deck_notes`, `deck_json`, `reports.onepager_compare.compare_deck_json`,
`slide_sentences(…, slides=, lanes=)` (Timeline). Fixtures (read-only): surface_uid `_list/_pair/_capacity_rows`;
deck_exports `_cap/_LINKS/_shaded_schedule/_where`; deck_population `deck_cases/session/today/AT_THE_FLOOR/SENTINEL/MARKS`.

## QC-3 — premises EXECUTED at H (each printed line from a probe in `$B/scratch/Pb-brief/probes/`)
- P1 TODAY (`p1_k.py`): `small timeline: K=1 … page1==old True`; `cap130 timeline: K=3 pages_items=[45, 45, 40] … old.left_off=15`;
  H's state: no `pages` key, `layout.left_off 15`, takeaway `1 swimlanes, 0 milestones and 130 activities on one slide — 2027 to
  2027.`, notices `['left-off:Rows left off the slide — 15']`; `cap130 compare: K=3`, the same notice.
- P2 THE K = 1 INVARIANT'S INPUTS, whole population (`p2_k1.py`, 206 s): `cases 761` `K census {'1': 597, '>=2': 164}`; at K = 1 ONLY
  `layout_json 5` (= `AT_THE_FLOOR`) and `deck_notes==old.notes 1 ['compare-030-long-lanes+dense+risks']` differ; `deck_lanes`,
  `deck_link_notes`, `deck_links`, `continued/more empty`, `old.left_off empty`: equal on all 597.
- P3 THE K = 1 STATE, H vs PROXY (`p3_dump.py`/`p3_diff.py`, 95 cases, regions in): `{'K=1': 76, 'K=1 byte-equal but new keys': 71}`;
  `K=1 MOVES layout 5` (the five), `notices 1`, `regions.main 1` (compare-030); H twice `digests equal: 95 of 95`. K ≥ 2:
  `c3-ssi-compare-window 30` (!), `schedule-120-tasks-3-lanes-6-extras 4 […'sub', 'takeaway']`, `compare-276-many-lanes+links 2
  […'links', …'regions.rail']`.
- P4 WEIGHT (`weight.py`, `test_an_answer_for_the_largest_pair_stays_within_its_bound`'s steps): H `page bytes 1349436 … layout bytes
  273592`; PROXY (pages inlined) `page bytes 2298498 … pages (15, 1230733)`: RED, "2,298,498 B > 2,000,000 B" (swap bound held) → Q-Pb2.
- P5 THE PAINTER PAINTS ANY PAGE, unchanged (`p5_browser.py`, `p5b_span.py`: H's `LSSlide.paint` on `layout_json(deck.pages[k])`):
  `PAINT cap130 page 2/3: layout items 45 -> painted [data-key] 45 … sub ['… · slide 2 of 3'] cont ['Flight (continued)'] …
  pageerrors []`; `3/3: 40 -> 40`; `s120 page 2/4: 39 -> 39`, `4/4: 40 -> 40`; Px's shaded deck `painted page 3 of 3 {'spans': 1,
  'marks': 1} pageerrors []`. LOOKED `shots/H-paint-s120-p2.png`: page 2 whole, "slide 2 of 4".
- P6 [PB-03] (`p5_browser.py`): `inside fixed zone: DOM svg boxes 3 sheets {'Letter': 1, 'A4': 1}`; `normal-flow twin: … {'Letter': 3,
  'A4': 3}`. P7 (`p7*.py`): `page.pdf()` fires `beforeprint 1 afterprint 1`; built in `beforeprint` (normal flow, `.ls-root` hidden by a
  body class) → `{'Letter': 3, 'A4': 3}`, gone after `afterprint`; twin not built → `{'Letter': 1, 'A4': 1}`.
- P8 LINKS ACROSS PAGES (`p6_links.py`, `_cap(links=_LINKS)`, K 3): `deck_link_notes 2` (both ends of ONE link); proxy notice `Logic
  links not drawn — 2 of 3` while `links drawn flags: [False, True, True]` (ONE not drawn) — the count is NOTES (Pq's P7 same trap).
  H's flags `[False, True, False]`.
- P9 ZF-09 (same probe): `timeline-006-many-lanes K 2 deck_lanes 38 page1 lanes 20 old lanes 35`; H takeaway `35 swimlanes, 29
  milestones and 40 activities on one slide`, HUD `35`; proxy `38 swimlanes, … on 2 slides`, HUD `38`.
- P10 K = 1 DOM at H (`p8_dom.py`, example, outside `#lsSlide`/`#lsToasts`, twice equal): `/onepager elements 594 ids 92 ids sha256
  769628da7e5ba64a slide svg elements 143`; `/onepager-compare … 878 … 99 … ccbc287568f5ab48 … 194`.
- P11 grep `tests/`: `_left_off_notices` → schedule_card, schedule_words (TABLE), surface_uid; `_left_off_titled` → schedule_card;
  `studio_state` → change_log_complete, surface_uid, reports `test_onepager_schedule_tables`, web `test_onepager_matching_notice`;
  `api/preview` → studio_api; `ls-print-zone` → studio_browser; `lsSlideBox` → page_hygiene_browser; NONE name the models, `PageModel`,
  `_link_notices`, `_layout_blob`, the JS functions, the two "one slide" phrases, any new id/class. Keep byte-exact the anchors tests
  patch: `grep -rn '"lodestar_studio\.\(js\|css\)": (\|assets\["lodestar_studio' tests` (6 JS, 5 CSS) and `body.ls-app *{visibility:hidden}`.

## BUILD (P-PLAN b.6 as amended; the LAYOUT decides everything drawn — no K, part or count of your own)
1. MODELS ON THE DECK. `PageModel` gains LAST `deck: Deck | None = None`; the models call `onepager_deck` / `onepager_compare_deck`
   (same args); `layout = deck.pages[0]` (None ⇔ deck None); other branches unchanged. Timeline `timeline_sentences(…,
   slides=len(deck.pages), lanes=deck_lanes(deck))` and HUD `SWIMLANES` = `deck_lanes(deck)` (NUMBERS, ZF-09). Compare: words
   unchanged. "Read with an assumption" = `deck_notes(deck)` + the doc's notes as today; NO left-off notice (P2). Q-Pb3 DEFAULT:
   delete `_left_off_notices` / `_left_off_titled` and the imports left unused (as Px deleted `_left_off_notes`).
2. LINKS OVER THE DECK. `_link_notices(links, notes, drawn)`: items = `deck_link_notes(deck)` (each once, page order — a cross-page
   link names BOTH ends, R-25 (4)); the COUNT = links drawn on no page (`(pred, succ, kind) not in {deck_links}`) — Q-Pb4, NUMBERS.
   `drawn` in `studio_state` AND `_links_section` from `deck_links(deck)`.
3. `/api/state` (LP8): `"layout"` = page 1 (unchanged meaning); NEW, appended LAST in `state` (before `regions` is added): `"pages"`
   (every page's `layout_json` / `compare_layout_json`, page 1 included — Q-Pb1), `"continued"`, `"more"` (the deck's lists); all
   three `None` when `layout` is None. `/api/preview` (`_preview`): the deck on the copy; `"layout"` = its page 1, plus `"pages"`,
   `"continued"`, `"more"`. Q-Pb2 DEFAULT: `studio_page` pops `pages` from the HTML boot block (as `regions`); the script, booting
   with `continued.length >= 2` and no `pages`, asks `GET /api/state?page=…` once and applies it.
4. THE PAGER [PB-17]: created by the SCRIPT only when K ≥ 2, right after `#lsSlideBox` (re-created after every `swap`): `#lsPager.
   ls-pager` = `#lsPagePrev` (aria-label "Previous slide") · `#lsPageOf` ("Slide k of K", `aria-live="polite"`) · `#lsPageNext`
   ("Next slide"); disabled at the ends (no wrap). K = 1: NO element, no class, no listener effect (P10's census). `view.at` (0-based)
   survives `apply` while `< K`, else K − 1; a page change is CLIENT-ONLY: `LSSlide.paint(host, S.pages[at], …)`, then `rings()`,
   `paintMarks()`, full screen repainted if open. Link picking works on the page shown (keys are global; `linkableSet` unchanged).
5. KEYS: ← / → / PageUp / PageDown when K ≥ 2, focus not in a field (`typing`), no modifier, palette / tour / demo not running:
   `preventDefault`, move one page; also in full screen (`openFull` paints `S.pages[at]`; Esc keeps closing it first).
6. PREVIEWS and demos use the page shown: `pages[min(at, len − 1)]` (`layout` with no `pages`); the pager text is the state's.
7. PRINT [PB-03]: K = 1 → H's path untouched (the fixed zone, one sheet). K ≥ 2 → on `beforeprint` (and in `printSlide` before
   `window.print()`): body class `ls-paged`; `#lsPrintPages` appended to `body` (OUTSIDE `.ls-root`), K `.ls-print-page`, each
   `[.ls-mark-bar.ls-print-mark][host painted with page k][.ls-mark-bar.ls-print-mark]`, `paintMarks()`; removed (and the class) on
   `afterprint`. CSS (tokens only): screen `#lsPrintPages{display:none}`; print `body.ls-app.ls-paged .ls-root{display:none!important}`,
   `#lsPrintPages,#lsPrintPages *{visibility:visible}`, `.ls-print-page{break-after:page;…}` sized to one landscape sheet on Letter AND
   A4, `.ls-print-page .ls-print-mark{display:block;print-color-adjust:exact}`; keep `body.ls-app *{visibility:hidden}` byte-exact; no
   colour literal (`test_the_studios_stylesheet_holds_no_colour_literal_but_the_three_named`). LAW 1: every sheet carries both strips.
8. WORDS [PT-13] (Q-Pb5, the operator's to reword): `TOUR` "export" → "POWERPOINT hands back every slide the page shows, as native,
   editable shapes. …" (rest as H); `list_to_slide`'s caption KEPT (it animates the example list: one slide). No sheet stem in any new
   literal (the words census; `hits(canon(script)) == []` on the JS).

## TESTS (each SEEN red first on an H copy by name; expected values from the DECK / H's printed literals, never from your code)
NEW `test_lodestar_deck_studio.py` (no browser):
- `test_a_fitting_list_is_the_old_studio_plus_three_keys` — every 20th `deck_cases()` + all `d2b`/`schedule`/`deck23` K = 1 cases:
  sha256 of `studio_state` (regions in) MINUS the three keys == H's digest, a LITERAL per case printed by your probe on an H copy; `pages == [layout]`, `continued == more == [[]]`. The five `AT_THE_FLOOR` BY NAME: `layout ==
  layout_json(deck.pages[0])` ≠ H's (d.12 / R-25 (2)); compare-030's "assumed" items moved too. RED at H: the three keys missing only.
- `test_a_k_slide_list_shows_every_page_and_leaves_nothing_off[timeline|compare|schedule|ssi-window]` (cap130 K 3, its pair, s120-3-6
  K 4, c3 K 30): `len(pages) == K`, `layout == pages[0]`, each item once over the pages, no `left-off` notice nor "does not fit one
  slide", the K-slides sentence first in "assumed". RED at H: `left-off`, 15.
- `test_the_headline_and_the_hud_count_the_deck` (NUMBERS): timeline-006 `38 swimlanes, 29 milestones and 40 activities on 2
  slides — …`, HUD 38; cap130 `… 130 activities on 3 slides …`, sub "exports the 3 slides". RED at H: 35 / "on one slide".
- `test_links_are_drawn_and_counted_over_the_deck` (NUMBERS): `_cap(links=_LINKS)` → `drawn` `[False, True, True]` in the state AND the
  rail ("drawn"/"not drawn"), notice `Logic links not drawn — 1 of 3`, both "is on slide" notes its items. RED: `[False, True, False]`.
- `test_the_preview_answers_the_deck` — cap130: `pages` K, `layout == pages[0]`, `today` on every page, session untouched. RED: no key.
- `test_law_1_the_pages_carry_data_only` — selected extras: MARKS only as JSON string values, SENTINEL (UNSELECTED) nowhere in
  `/api/state` or the HTML; no key beyond `layout_json`'s in a page.
- `test_the_boot_page_carries_no_pages` (Q-Pb2 default): cap130's HTML boot block has no `pages`, `/api/state` has 3.
NEW `test_lodestar_deck_browser.py` (ONE browser, `chrome_kwargs()`, pageerrors `[]` each):
- `test_one_slide_has_no_pager_and_the_old_dom[timeline|compare]` — P10's literals (594/92/769628da7e5ba64a/143; 878/99/
  ccbc287568f5ab48/194); no `#lsPager`, `#lsPrintPages`, `.ls-pager`.
- `test_the_pager_walks_the_deck` — cap130 (`_list`): "Slide 1 of 3"; Next → painted keys == page 2's; Prev; → ← PageDown PageUp;
  ends disabled; typing in `#lsTitle` pages nothing; aria names.
- `…full_screen_shows_the_page_shown_and_pages_with_the_keys`; `…page_shown_survives_a_change_or_falls_to_the_last` (title edit keeps
  page 3; a window leaving K 2 shows 2); `…link_is_picked_on_the_page_shown`; `…preview_paints_the_page_shown` (scrub on page 2).
- `test_print_gives_every_page_its_own_marked_sheet[cap130|s120]` — `_pdf_pages` == K on Letter AND A4; each `.ls-print-page` 2 visible
  strips with the marking text; gone after. K = 1 example: 1.
- `test_a_later_page_paints_its_finished_part` — Px's `_shaded_schedule` page 3: `.lss-done-span` 1, `.lss-done-mark` 1.

## PINS THAT MOVE (each red on the PROXY or by reading, re-pinned BY NAME; reason: "nothing is left off the studio's slide")
- surface_uid (proxy `3 failed, 23 passed`): `test_rows_left_off_a_full_slide_are_a_warning_of_their_own[timeline|compare]` → K
  slides, no left-off notice; `test_mutation_without_its_own_notice_…` → twin: a model on the OLD seam (`left_off` 15) is named.
- schedule_card (`1 failed, 23 passed`): `test_the_left_off_lead_of_a_schedule_slide_is_said_in_tasks` (`density[0] in shown`) → the
  K-slides sentence in a schedule's words, never "left off" (Q-Pb3: its plumbing half goes).
- schedule_page (`2 failed, 537 passed`): `test_a_crowded_schedule_says_one_swimlane_and_an_excel_list_keeps_its_words` page half
  (`len(said) == 1` got `[]`) → "This schedule needs K slides …" once, " · 1 swimlane · " held, Excel control "This list needs K
  slides …"; its pptx half is Px's. `test_an_answer_for_the_largest_pair_stays_within_its_bound`: HOLDS under Q-Pb2's default (P4).
- schedule_words (proxy `9 failed, 102 passed`): `test_a_schedule_slide_that_leaves_tasks_off_names_them_by_unique_id` (api half),
  `test_the_left_off_sentences_of_a_schedule_slide_speak_of_tasks[timeline|compare|workbook-notes]` (all three read the STATE's
  `left_off` as their witness: take it from the OLD seam), `test_an_excel_session_keeps_every_one_of_these_sentences` (same),
  `test_the_studios_own_sentences_speak_of_a_schedules_tasks[left-off-title]`, `test_a_mixed_pair_keeps_the_excel_words_of_the_
  studios_own_sentences[panel-and-left-off]`, `test_the_census_sees_the_sheet_words_of_an_excel_session` (the reached set loses the
  left-off functions), `test_no_sentence_about_a_schedule_cites_a_sheet[reports.onepager.legend_chips_note]` ("the census never
  reached": chips never yield on the deck path [PT-01] — drop it from the parametrisation, by name); with Q-Pb3: `TABLE`'s
  `web.lodestar_studio._left_off_notices` entry (else `test_every_function_that_carries_a_sheet_word_is_typed` red, predicted).
- HOLD (proxy, passed): change_log_complete 6 (window: real reason), studio_api 27 (`STATE_KEYS` superset), restore_api 15,
  schedule_controls 51, data_date 1, page_hygiene 13, schedule 28, bounds 12, schedule_actions 44, server 197 (intake linked),
  schedule_tables 15, matching_notice 18; studio_browser's one-sheet pins (K = 1). Pq's: `tests/web/*` left-off lines; Px's: exports.

## MUTANTS (cap 4 — raised; scratch COPY; each red BY NAME)
M1 pager in the HTML at K = 1 → `test_one_slide_has_no_pager_and_the_old_dom`. M2 print pages inside the fixed zone → `test_print_…`
(1 ≠ K; the DOM alone passes). M3 headline / HUD lanes from page 1 → `test_the_headline_and_the_hud_count_the_deck` (20 ≠ 38). M4
link count from notes → `test_links_are_drawn_and_counted_over_the_deck` ("2 of 3").

## MUST HOLD (planner's guess; PLAN-R 3 decides; one file at a time)
Your files; `test_record_2_2.py` ("22 passed"); every file P11 names; lodestar `{studio,frame,page_hygiene,schedule_page (re-run
`…left_to_navigate_are_counted` ALONE),schedule_card,glyph_table,page_space,progress,launch}_browser`, `launch`, `studio_schedule_
controls`, `server` (worktree); reports `test_onepager_summary_fit`, `test_onepager_deck*`; web `test_axis_titles`,
`test_monolith_split_contract`; `tests/guards`, `tests/installer`. Lockstep `test_lodestar_pyz.py` + installer wheel: EXPECTED red, "REBUILD NEEDED: lodestar_studio.py, lodestar_
studio.js, lodestar_studio.css, server.py".

## GATE
The common gate + `ui-change` DoD; `node --check` the JS; the 3.10 probe of `studio_state` on cap130 (K 3) with the uv 3.10.

## RENDERS (budget 8; `chrome_kwargs()`; `$B/scratch/Pb/shots/`; LOOK at 3, one line each)
K = 2 `schedule-120-tasks-3-lanes-2-extras` (a LodestarState's `onepager` set as `deck_population.session` does): page 2 + pager in
Dark, Bright, High contrast, Console (4); its print, two sheets → PNG (2); the shaded deck's page 3 Bright (1); K = 1 example Dark (1).
LOOK: Dark page 1 (pager legible, off the slide), Bright page 2, print sheet 2 (both strips, slide whole, white ground).

## NUMBERS and LAW 1 — stage E (list each with its proving line in your RETURN)
NUMBERS: headline "on K slides" + its lanes = `deck_lanes` (timeline-006: 38 / page 1 20 / H 35); HUD SWIMLANES; link-notice count;
"Slide k of K"; sheets == K (Letter, A4).
LAW 1: both marking strips on every printed sheet; `pages` carry only `layout_json` keys (sentinel absent); the pager / notices carry
counts and drawn names only; H's printed sheet carries NO source line (Q-Pb6).

## CROSS-STAGE (printed lines force each)
1. Pq owns `web/onepager*.py` page bodies; you only call the seams and Timeline `slide_sentences` (Pa's); Compare's stays (Pq P10);
   `left_off_notice` stays POLARIS²'s — you stop importing it.
2. YOUR `schedule_words` census types Pq's modules' names: Pq's default adds/deletes none (Q-Pq3); at the G4 join the lead re-runs
   `test_every_function_that_carries_a_sheet_word_is_typed`.
3. One link-count rule for both programs (Pq's Q-Pq2): the lead rules Q-Pb4 with it.
4. D2e (G5) owns `lodestar_studio.py` AFTER you (its page line lands on your model). `lodestar_slide.js` (D2p): unchanged (P5).
5. `web/app.py`: NOT needed (`grep -c lodestar_studio src/schedule_forensics/web/app.py` → `0`; `lodestar/server.py` serves it).

## LEAD DECISIONS (default built · cost of each side)
- Q-Pb1 `pages` at K = 1 holds page 1 (LP8, DEFAULT) · +1 layout per reply (compare-030: 130,958 B in 422,379 B) vs `null`.
- Q-Pb2 the lead's `WEIGHT_BYTES` (2 MB): DEFAULT keep it — `pages` out of the HTML boot block, one `/api/state` fetch at boot when K
  ≥ 2 (page ≈ 2,298,498 − 1,230,733 B, estimate) · vs inline and re-pin the bound (P4: 2,298,498 B; simpler script).
- Q-Pb3 delete dead `_left_off_notices` / `_left_off_titled` (DEFAULT; −1 TABLE line, two tests rewritten) · vs keep, typed and dead.
- Q-Pb4 link count = links drawn on no page (DEFAULT; NUMBERS) · vs notes ("2 of 3" for ONE undrawn link, P8).
- Q-Pb5 the TOUR's export words (DEFAULT reworded as BUILD 8; caption kept) · the operator's to reword.
- Q-Pb6 (LAW 1 FINDING, pre-existing): H's printed studio sheet has no SOURCE line (`.ls-prov` is outside the print zone;
  `test_print_is_the_slide_alone_marked_on_white_on_one_sheet` asserts `stray == []`). DEFAULT: each K ≥ 2 sheet = H's sheet ·
  vs a source line on every sheet (moves the K = 1 print pin).

## WHAT FELL (older Pb draft / P-PLAN at d20f393d)
1. "K = 1 state byte-equal but the new keys": 592 of 597 — the five `AT_THE_FLOOR` move (P2/P3). 2. "`#lsPrintPages` in the normal
flow" is not enough: `.ls-root` must leave too (P6); built at print time (P7). 3. [PT-06] link notices: items yes, COUNT no (P8).
4. ZF-09 has a second count, the HUD (P9); `drawn` two sites. 5. Scrubber and demos paint page 1 (IN). 6. MUST HOLD missed the weight
bound (P4) and the census's reached set. 7. Compare has no headline K (Pq P10). 8. Line numbers (L469/L586/L817/L2654): by name.
UNVERIFIED: K = 30 paint/print time (c3); one `.ls-print-page` per sheet at both sizes; the boot fetch (Q-Pb2); keys under the tour;
every render; Q-Pb2's estimate.

## RETURN (≤ 300 words, `$B/notes/Pb-RETURN.md` and your answer) — the common list, plus K per fixture, each P-line re-printed on your
tree, the three LOOKs, pins moved (old → new), the Q-Pb defaults as built, `OWNS-CHANGE REQUESTED` lines, NUMBERS / LAW 1 lines.
