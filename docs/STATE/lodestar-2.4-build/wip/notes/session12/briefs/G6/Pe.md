DRAFT by Pe-plan (A178, Opus 5.5), 2026-12-08 ~16:40Z, at d5935f66 (G5 = Pj + D2e joined and pushed). The attacker re-checks every line.
Read FIRST, WHOLE: `_COMMON-R4.txt` (its LAST block wins), LEAD-RULINGS A176, A177 (R-3, R-22, R-24, R-26 bite), A178 (R-32, R-37, R-43,
R-44, R-45, R-52 (3), R-55, R-56 bite), PLAN-R §2 G6 row and §3, JUDGE-P F-2, `planR/STAGE-E-G5.md`. Superseded: `planP/briefs/Pe.md`.
# Brief Pe (PLAN-R, G6, the LAST build stage) — THE DECK RENDER JUDGE ACROSS BOTH PROGRAMS; LAW 1 per page and sheet; F-2; the look

id `Pe` · G6 alone · after Pj + D2e (G5, joined at d5935f66) · worktree `$B/wt/Pe` at the head the lead names (else STOP) · notes
`$B/notes/Pe.md` · scratch `$B/scratch/Pe/`. Planner's probes: `$B/scratch/Pe-plan/probes/` (p1-p6, b1-b2), outputs `…/out/`, tree
`…/t` (`git archive d5935f66`, import printed). THE TASK: ONE session served to BOTH programs is judged page by page across every
painter each program has; every page and sheet carries LAW 1's marks; F-2 is held on the exports and through both pagers, and LOOKED
at; the real files are looked at in probes; then the whole gate, the 3.10 file and the archive `--check`. Pe writes NO `src/` line.

## You OWN (NEW, tests only)
`tests/reports/test_onepager_deck_render.py` (NO browser: the exports of both programs' routes), `tests/lodestar/test_lodestar_deck_page.py`
(NO browser: LODESTAR's studio end to end over real HTTP), `tests/web/test_onepager_deck_render.py` (THE browser module: both programs'
screens and sheets). Every other file is read-only, its helpers imported by bare name (never edited). A src defect, or a helper you
must change: `OWNS-CHANGE REQUESTED: <file> because <printed line>` and STOP that part — it is the lead's, not Pe's.
R-52 (3): the text `.chromium.launch(` (and any playwright import) ONLY in the browser module; the two others never name it, comments
included (`tools/browser_modules.py` is a regex over file text; CI's browser job fails on any skip, ci.yml "a skip is a FAILURE").

## IN — anchors by name (re-find each at your head)
Deck: `web.onepager.onepager_deck`, `web.onepager_compare.onepager_compare_deck`, `reports.onepager.deck_json`, `deck_lanes`;
`web.onepager_common.timeline_source` / `compare_source`; `web.chrome._cui_marking`. Routes: POLARIS² `create_app(st)` GET
`/export/pptx|xlsx/onepager`, `/export/pptx|xlsx/onepager-compare` (NO PDF route, NO restore route — R-22); LODESTAR `LodestarServer(0, st,
clock)` GET `/api/state?page=`, `/export/{pptx,pdf,xlsx}/onepager[-compare]`, POST `/onepager/upload`, `/onepager/restore/upload`, `/marking`,
`/undo`. Pages: studio `#lsPager`/`#lsPageNext`/`#lsPageOf`, `#lsPrintPages`/`.ls-print-page`; POLARIS² `#opPages`/`#opcPages`,
`#opPager`/`#opPageNext`, `#opPrintPages`/`.op-print-page`, `#opHost[data-source]`. Helpers (import, never edit):
`tests/lodestar/lodestar_probe` (`request`, `multipart`, `upload`), `web.onepager_twin.twin_xlsx`, `reports.page_space_population`
(`session`, `timeline_cases`, `compare_cases`), `reports.page_space_painters` (`dom_scene`, `SVG_TEXTS`), `reports.deck_oracle`,
`web.browser_chrome.chrome_kwargs`, the shape / PDF readers of `tests/reports/test_onepager_deck_exports.py` (`_slides`, `_shapes`,
`_pdf_pages`), Pj's `_pdf_paints` / `_sheets` (`tests/web/test_onepager_deck_browser.py`), D2e's pair (`test_onepager_painters_render`
`pair`, `PAIR_PAGES`), the views / themes lists (`VIEWS`, `THEMES`) and the sweeps of `test_lodestar_progress_browser.py` /
`test_onepager_page_space_browser.py`.

## DEDUPLICATED — what G5 (and G2-G4) already hold, BY TEST NAME: Pe writes NONE of these again
- K slides per export, alt text bare, one record, restore of a K deck (function level): `test_onepager_deck_exports.py::
  test_a_k_slide_deck_is_k_slide_parts_in_order`, `::test_a_continued_swimlane_is_written_bare`, `::test_the_pdf_carries_one_record`,
  `::test_a_k_slide_deck_restores_the_same_deck[pptx|pdf]`, `::test_a_k_slide_compare_deck_restores_from_its_alt_text`.
- Strips + source on every slide / PDF page (the action, LODESTAR's name): `::test_every_slide_and_page_carries_the_marking_and_the_source_
  {pptx,pdf}`; the sentinel on a schedule deck: `::test_law_1_on_a_k_slide_schedule_deck`.
- Exports as rendered per page (poppler / LibreOffice, LOCAL-ONLY): `test_onepager_painters_render.py::test_the_pdf_as_poppler_reads_it_keeps_
  the_page[*-dense]`, `::test_the_deck_as_libreoffice_renders_it_keeps_the_page[*-dense]` (R-26); the schedule PAIR's five painters on
  LODESTAR: `::test_the_pair_is_what_this_module_says`, `::test_each_exported_slide_of_the_pair_names_its_runs_finished_parts_and_marks`,
  `::test_the_restored_pair_draws_each_slide_as_it_was`, `::test_law_1_the_pairs_exports_carry_no_unselected_value_and_no_undrawn_targets_
  name`, `test_lodestar_progress_page.py::test_the_studio_paints_each_slide_of_the_pair_as_its_deck_page`, `::test_each_printed_sheet_
  carries_its_slide_its_strips_and_its_source`. The old Pe item "five painters per page" for the PAIR on LODESTAR: DROPPED (held).
- Every page as painted, default view / theme: LODESTAR `test_lodestar_page_space_browser.py::test_the_slide_as_painted_keeps_the_page[*-dense]`
  (R-34); POLARIS² `test_onepager_page_space_browser.py::test_every_slide_of_every_deck_of_the_population_is_painted_through_the_pager`
  (44 + 64 decks, Pj-v2-r2 "none dropped"); inside-bar ink in four themes on every slide of the dense pair: `::test_every_text_inside_a_bar_
  is_set_in_its_bars_contrast_ink[*]`; done-span text in four views + print (ONE slide): `test_lodestar_progress_browser.py::test_every_
  text_over_a_done_span_reaches_wcag_aa[*]`.
- Print = K marked sheets with ONE source line: POLARIS² `test_onepager_deck_browser.py::test_print_gives_every_slide_its_own_marked_sheet[*]`,
  `::test_the_slides_and_the_sheets_carry_the_marks_as_text[*]`, `::test_the_source_line_prints_in_an_ink_that_reads_on_white[*]`;
  LODESTAR `test_lodestar_deck_browser.py::test_print_gives_every_page_its_own_marked_sheet[cap130|s120]`, `test_lodestar_progress_page.py::
  test_law_1_a_file_named_with_the_five_marks_reaches_every_sheet_as_text[*]`, `::test_an_undrawn_targets_name_is_on_no_printed_sheet`.
- F-2 BY TEST on LODESTAR's painter (a hand layout painted by `_PAINT`): `test_lodestar_progress_browser.py::test_a_swimlane_band_takes_its_
  legend_chips_hue[11-lanes|deck-page-4]`, `::test_a_finished_span_takes_its_swimlanes_colour_never_its_place[*]`.
- Headline / subtitle K and swimlanes: `test_onepager_deck_layout.py::test_the_subtitle_and_headline_count_the_deck`,
  `test_lodestar_deck_studio.py::test_the_headline_and_the_hud_count_the_deck`, `test_onepager_deck_page.py::test_the_headline_counts_the_deck`.
- HTTP restore at K = 1 (4 items): `test_lodestar_restore_api.py::test_a_timeline_export_restores_the_slide_its_links_and_its_risks[*]`, `::test_a_
  compare_export_restores_both_lists_and_lands_on_the_compare_page[*]`.
WHAT REMAINS PE'S (nothing above judges it): (1) ONE session across BOTH programs, page for page, every painter each has; (2) LODESTAR's
four views and POLARIS²'s four themes on EVERY page of a deck through the pager; (3) F-2 on the EXPORTS and through both pagers on a deck
served for real, and by eye; (4) LAW 1 per page / sheet on one session in both programs (the Excel-list sentinel on LODESTAR's sheets is
held nowhere); (5) the studio over HTTP at K >= 2 (pptx / pdf / xlsx, restore); (6) R-56 made visible; (7) the look; (8) the gate.

## QC-3 — premises EXECUTED at d5935f66 by the planner (re-run each at your head; printed line in your notes)
- E1 (p4) the two programs serve the SAME deck: LODESTAR `/api/state` `pages` vs POLARIS² `#opPages`, one session: `timeline-005` K 2 [58, 52],
  `timeline-006-many-lanes` K 2 [36, 33], `compare-068` K 3 [35, 30, 32] — equal but for `subtitle` / `subtitle_lines` (the CLOCK words: my
  LODESTAR clock was the data date, POLARIS²'s the real clock). UNVERIFIED that they are equal byte for byte under ONE frozen clock.
- E2 (p6b) the two routes' pptx of one session: same members (21 / 23), each equal after the program's name -> X ("POLARIS²", "LODESTAR")
  except slide 1's settings JSON spelling "POLARIS²" — the builder adds that spelling and prints the result.
- E3 (p5) F-2 on the export TODAY: `timeline-006` pptx slide 1: 20 lanes, 10 with index >= 10; slide 2: 18 lanes, 18 >= 10 — each "Lane edge"
  fill == its "Legend: <lane>" fill (0 differ). pptx.py / pdf.py read `lane.color` everywhere (grep).
- E4 (p3) population decks with a lane index >= 10: timeline 42 (34 K >= 2), compare 46 (44); e.g. `timeline-006-many-lanes` K 2 (max 37),
  `compare-014-…` K 3 (max 44). (p2) the real files under Event / CAM / CLIN / CA-WBS / EVT reach NO index >= 10: F-2's look is synthetic.
- E5 (b1, chromium, pdftotext LOCAL) R-56 REPRODUCED: POLARIS² `/onepager` `timeline-005` with a slide: Letter 2 [2, 2], A4 2 [2, 2]; with a
  window holding nothing (1990-01-01..02): Letter 6 sheets, marking per sheet [1, 0, 0, 0, 0, 1], A4 5 [1, 0, 0, 0, 1];
  `/onepager-compare` `compare-068`: slide 3 [2, 2, 2]; nothing: Letter 17 [1, 0 x 15, 1], A4 16 [1, 0 x 14, 1].
- E6 (b2) LODESTAR's studio, same list: deck Letter / A4 2 sheets, each marking 2 + source; NO SLIDE: ONE sheet, 0 words (blank, no strip).
- E7 a count of `.cui-banner` in the print DOM CANNOT see a fix by `position:fixed` (2 elements, printed on every sheet): the R-56 pin reads
  the PDF per sheet; CI's browser job has no poppler (R-45) -> Pj's `_pdf_paints` stream reader extended to the strip's FILL per sheet.
  UNVERIFIED that the strip's fill is findable per page in Chromium's stream: prove it on the slide sheets (green) and the no-slide print
  (red at sheets 2..n-1) BEFORE building on it; if it cannot, STOP that part and say so (the lead takes option B, below).
- E8 (p1, real files, clock 2025-06-02 = MY choice, not the files' status date) `Large_Test_File2` Event / Handoff: 186 items, K 3 [60, 87, 39],
  label 5.0, continued [[], [0], [0]]; `Large_Test_File` Event / Handoff 185, K 2 [104, 81]. 4 extras through `build_deck(doc.items)` moved
  NOTHING — UNVERIFIED that extras reached the labels on that path: the look goes through the studio's own forms.
- E9 upload of `twin_xlsx(case.rows)` by `/onepager/upload` lays out the deck `pop.session(case)` does: UNVERIFIED — print it first.

## BUILD (red first for each; expected values TYPED with their provenance, never read back from the thing judged)
A. `tests/reports/test_onepager_deck_render.py` (no browser; clock frozen to ONE day for both programs; POLARIS² by `TestClient(create_app(st))`,
   LODESTAR by a live `LodestarServer` on port 0 — assert the port is not 8797-8813 nor 47931):
 A1 `test_both_programs_export_the_same_deck_but_for_the_programs_name[timeline|compare]` — `timeline-006-many-lanes`, `compare-068`: pptx
   member names equal; every member equal after the name map (E2); slides == K typed (2 / 3, E1); the xlsx the same way (print what differs).
 A2 `test_every_exported_page_of_both_programs_is_marked_and_says_its_route_source[…]` — every pptx slide of BOTH routes and every PDF page of
   LODESTAR's (annex included): both strips == `_cui_marking(st)[1]`, ONE "Source" == the line TYPED per program ("… by POLARIS²" /
   "… by LODESTAR"; the clock's date); a session with the five marks as FILE name, task and swimlane and the sentinel `S1<b>&"'` in an
   UNSELECTED column: names whole as text, sentinel in no member / stream / xlsx cell; twin: the column SELECTED -> found.
 A3 `test_f2_each_swimlanes_edge_and_chip_share_a_hue_on_every_exported_slide[pptx|pdf]` — `timeline-006`, `compare-014`; asserts first
   that some lane on each slide has index >= 10 (E3/E4), then edge fill == chip fill per lane per slide.
B. `tests/lodestar/test_lodestar_deck_page.py` (no browser; real HTTP):
 B1 `test_a_deck_goes_round_the_studio_over_http[timeline|compare]` — load by `/onepager[-compare]/upload` (E9), `/api/state` `pages` K and
   items per page typed (E1); export pptx / pdf / xlsx by the routes (pptx slides == K, pdf pages >= K); `/marking` unclassified -> every
   slide / page strip says so; clear; each export back through `/onepager/restore/upload` -> `pages` deep-equal to before, K equal;
   `/undo` -> cleared. The schedule pair is D2e's (DEDUPE) — one schedule (D2e's PRIOR alone) through the same round, K typed from D2e.
C. `tests/web/test_onepager_deck_render.py` (THE browser module, ONE browser, pageerrors `[]`, sheets by `/Type /Page` + print-media DOM,
   never poppler; `timeline-006-many-lanes` (K 2) and `compare-068` (K 3), each served to BOTH programs at once, one frozen clock):
 C1 `test_both_programs_paint_every_page_of_one_deck_alike[timeline|compare]` — per page k: painted keys / texts on LODESTAR (its pager) ==
   POLARIS² (its pager) == deck page k; each program's print sheet k the same keys, both strips, ONE source line == that program's route
   line, sentinel nowhere on any sheet; LODESTAR's pptx slide k / pdf page k and POLARIS²'s pptx slide k hold page k's keys (alt text /
   blocks); `deck_oracle.judge` `[]`. LAW 1 — the lead's model.
 C2 `test_every_page_reads_in_every_view_and_theme[lodestar-{dark,bright,contrast,console}|polaris-{console,daylight,apollo,jarvis}]` — every
   page via the pager: `dom_scene` problems `[]`; every text >= 4.5:1 on its ground (the imported sweeps); F-2: each band's fill == its
   chip's, attribute AND computed colour, the page asserted to hold a lane of index >= 10.
 C3 R-56 (OPTION A, the default the lead rules on): `test_a_page_that_draws_no_slide_prints_every_sheet_marked[timeline|compare]` —
   `@pytest.mark.xfail(strict=True, reason="R-56: …")`: POLARIS²'s two pages with a window that holds nothing, Letter and A4: per sheet the
   strip's fill found (E7); XFAIL today ([1, 0 …, 1]); a POLARIS fix turns it XPASS -> red -> the marker goes, by name. Its SLIDE-sheet twin
   (a page with a slide) is NOT xfail and green — proves the instrument. ALSO pinned (default, lead rules): the studio's no-slide print is
   ONE sheet carrying no word (E6).
D. THE LOOK (probes only, never a test; budget 10 shots, LOOK at 8; `$B/scratch/Pe/shots/`; no task name in any note): F-2 — studio page 2
   of `timeline-006` in the four views, POLARIS² page 2 in daylight; the real `Large_Test_File2` Event / Handoff (committed golden
   `tests/fixtures/golden/fuse_ltf/…mspdi.xml.gz`, non-CUI, gunzipped into scratch) with 4 extras through the studio's forms, Dark, page 1
   and 2 + a printed sheet: one line each — can a reader tell there is another page, and where a split swimlane continues? A177 R-3's two
   by-eye items on the pair's pptx via LibreOffice (LOCAL): the span over the bar's white line; the 1-pt mark under an inside label.
E. THE GATE (PLAN-R §3 G6; one process at a time; a run past 4 min in the background, checked within 4): your three files; CLAUDE.md
   "Commands" WHOLE (ruff, format, mypy, bandit, `pytest -q` whole in two halves with `--cov` as the G5 join, node --check x every static
   .js); `pytest -m parity`; `LODESTAR_PYTHON310=$(uv python find 3.10) python -m pytest tests/lodestar/test_lodestar_py310.py`;
   `python tools/lodestar/build_lodestar.py --check`; `tests/guards/test_browser_resolver.py` (your browser module in the census).

## Red first — Mutants (cap 9; scratch COPY or `page.route` rewrite; each red BY NAME; never in the worktree)
MA1 POLARIS²'s pptx route writes `deck.pages[:1]` -> A1. MA2 the strips only on slide 1 (`if k == 0`) in the pptx painter -> A2 (slide 2).
MA3 the pptx "Lane edge" from `lane.index` -> A3. MB1 `/api/state` `pages` null at K >= 2 -> B1. MB2 the pdf route writes page 1 only -> B1.
MC1 POLARIS²'s script paints `pages[0]` on every Next -> C1 (page 2). MC2 `lodestar_slide.js` band from `PAL[index % 6]` (H's line) -> C2
(lodestar-*, the page with index >= 10). MC3 a view's `--text-muted` set to its ground -> C2 (that view only). MC4 base.css `.cui-banner
{position:fixed}` -> C3 XPASS (strict: red) — the pin can flip.

## Pins that move
None (new files). A red in any other file is a STOP for the lead (Pe changes no `src`).

## MUST HOLD (planner's guess; PLAN-R §3 decides)
Every file in DEDUPLICATED above, one at a time; tripwire `tests/reports/test_record_2_2.py` ("22 passed"); `tests/guards/test_browser_resolver.py`;
`tests/lodestar/test_lodestar_server.py` (worktree: 197 passed at G5); env-only reds as `_COMMON-R4.txt` names them.

## NUMBERS — the lead's model checks this (stage E)
K and items per page: `timeline-005` 2 [58, 52], `timeline-006` 2 [36, 33], `compare-068` 3 [35, 30, 32] (E1, p4 at d5935f66); pdf pages
>= K (annex); sheets == K on Letter AND A4; F-2's lanes of index >= 10 per slide 10 / 18 (E3); R-56's sheets 6 / 5 and 17 / 16 (E5, a
RECORD, not a pin); the real files' K (E8, probe, my clock). Each typed in the test with its provenance line.
## LAW 1 — the lead's model checks this (stage E)
Both strips == `_cui_marking` and ONE source line == the route's line on every pptx slide (both programs), every pdf page, every printed
sheet (both programs, K = 1 and K >= 2); the sentinel in no byte / sheet; the five marks as text; R-56's no-slide print visible as XFAIL.

## LEAD DECISIONS (default built)
Q-Pe1 R-56: (A) strict xfail C3 on the per-sheet PDF instrument (default) · (B) C1's sheet census scoped to slide sheets, the gap named in
the module docstring and the RETURN, no failing artefact (cheaper; nothing turns red when POLARIS is fixed) · NOT (C) silence.
Q-Pe2 the studio's no-slide print: one blank sheet without strips (E6) — pin "no word on it" (default) or ask the operator for strips.
Q-Pe3 the whole-suite run: Pe in the background (default) or the lead at the join.
## RETURN (<= 300 words; `$B/notes/Pe-RETURN.md` and your answer): the common list + E1-E9 re-printed at your head, the DEDUPE list
re-checked (a held test renamed or gone = a gap you fill), each mutant's red line, the LOOK lines, the gate's lines, NUMBERS / LAW 1 ids.
