# Pb notes (builder, G4, session 12 / A178) — started 2026-12-07 13:32Z
Worktree $B/wt/Pb HEAD d20f393d76d5 (checked 13:32Z). Read: _COMMON-R3, RULINGS A178/A177/A176, brief Pb, ATK-Pb/ATK-Pq/G4-CRITIC returns.
## Status
- reading code (QC-3 next)
## PLAN (13:50Z) — rulings R-27..R-38 applied
1 models on deck (PageModel.deck LAST; layout=pages[0]; deck_notes replace left_off rest; HUD/headline deck_lanes/slides) 
2 links: count = links drawn on no page; items deck_link_notes; drawn from deck_links (state+rail)
3 /api/state + /api/preview: pages/continued/more LAST, all null at K=1 (R-28); HTML pops pages; boot fetch takes pages only
4 pager (#lsPager/#lsPagePrev/#lsPageOf/#lsPageNext) K>=2 only; view.at rules R-36
5 keys: <-/-> (no field, no Ctrl/Meta/Alt/Shift); PgUp/PgDn only focus in #lsSlideBox/#lsPager or full screen
6 previews/demos page shown
7 print K>=2 #lsPrintPages built once (remove first) on beforeprint+printSlide; R-32 source line on EVERY sheet (K=1 too)
8 words R-31: TOUR export, palette print, _export_section
9 R-30: delete _left_off_notices/_left_off_titled + imports + TABLE line; legend_chips_note re-typed never:
10 pins: surface_uid, schedule_card, schedule_page, schedule_words (ATK-Pb-08), page_space_browser dense (R-34), studio_browser print (R-32)
## ASSUMPTIONS (QC-3) — to attack
A1 no studio JS binds ArrowLeft/Right/PageUp/PageDown -> grep: SURVIVED (only palette ArrowUp/Down, launch Escape; lodestar_view none)
A2 model.prov == export source? (R-32) -> probe
A3 K=1: deck page1 == old layout except AT_THE_FLOOR; deck_notes == left_off rest except compare-030; deck_link_notes == lay.link_notes; undrawn-count header == notes header
A4 /api/state has one side effect (_consume banner) -> boot fetch must not apply
A5 cap130 K3, timeline-006 K2 lanes 38, _cap(links) drawn [F,T,T] (re-print)
- q1 (13:58Z, unchanged tree): cap130 K 3 items [45,45,40]; H takeaway "...130 activities on one slide"; notices left-off 15; cap130links H drawn [F,T,F] deck [F,T,T], notes 2, H title "Logic links not drawn — 2 of 3".
- A2 FELL: prov 'SOURCE: long.xlsx · DATA DATE 2027-05-01' != pptx source 'Source: long.xlsx · 130 items · generated 2027-05-01 by LODESTAR' (compare: 'PRIOR: … DATA DATE' vs 'Prior: … · 130 rows · moves in calendar days · generated … by LODESTAR'). Producer: web/onepager_actions.py onepager_pptx/compare_pptx local `source = (f"Source: {doc.source} · {len(doc.items)} items · generated {made.isoformat()} by {generator}")`. R-32 -> STOP that part (model.prov not byte-equal; the producer is not exposed and onepager_actions.py is not mine). K=1 print pins NOT moved.
- q2 (14:05Z, H): 151 sampled cases (population every 20th + d2b/deck23/schedule all + AT_THE_FLOOR), 100 at K=1; H digests in scratch/Pb/probes/q2.out (16-hex of json sort_keys of studio_state regions in; "nolayout" = minus layout). K=1 states total 5.7 s.
## BUILT so far (14:30Z)
- lodestar_studio.py: PageModel.deck LAST; models on onepager_deck/onepager_compare_deck; deck_notes replace left-off; headline slides=K lanes=deck_lanes; HUD deck_lanes; _drawn(deck)+_link_notices(links, deck) count undrawn; deck_blob() pages/continued/more (null at K<2) LAST in state; studio_page pops pages; _left_off_notices/_left_off_titled DELETED + imports (replace, LEFT_OFF_LEAD*, left_off_notice, onepager_layout, onepager_compare_layout); words R-31 (TOUR export; _export_section fine print)
- server.py _preview: deck seam, layout=page 1, **deck_blob
- JS: pages()/pageOf()/shown(); pager() (#lsPager/#lsPagePrev/#lsPageOf/#lsPageNext, tabindex=0 on #lsSlideBox at K>=2); goPage; keys; view.at rules; previews/demos page shown; printPages()/noPrintPages() on beforeprint/afterprint + printSlide (awaits bootPages); boot fetch takes pages only; palette "Print the slide as PDF" -> "Print every slide as PDF"
- CSS: pager, #lsPrintPages offscreen-laid-out on screen (NOT display:none: lodestar_slide.js squeeze() measures text — a display:none host measures nothing), print rules for ls-paged.
(time note: my earlier "14:xxZ" stamps were guesses; real clock: 13:50Z at q2 end. Use date -u.)
- 14:05Z NEW tests/lodestar/test_lodestar_deck_studio.py (13 tests) and test_lodestar_deck_browser.py written.
  GREEN on build: first run "1 failed, 11 passed in 447.86s" (law_1 S1 too broad: 'S127-72' values) -> fixed (_forms of SENTINEL; '<b>'s' only in html; precompute bools — pytest's diff of a 300KB string made the failing run ~10 min); law_1 "2 passed in 7.00s".
- RED on H copy (scratch/Pb/h, test file copied in): `pytest tests/lodestar/test_lodestar_deck_studio.py` -> "13 failed in 96.78s": K=1 test 'pages keys' missing only (digests not reached at H: they were PRINTED on H by q2 and MATCHED on the build in another process => stable); K-slide 'scrub,loaded,reveal,regions' != pages keys; headline "35 swimlanes ... on one slide"; links [F,T,F] != [F,T,T]; preview/boot/law KeyError pages/continued.
- Re-pins edited: surface_uid (renamed test_rows_left_off_a_full_slide_are_a_warning_of_their_own -> test_a_list_past_one_slide_is_drawn_on_every_slide_and_nothing_is_left_off; mutation -> test_mutation_the_studio_on_the_old_slide_is_named), schedule_card (test_the_left_off_lead_of_a_schedule_slide_is_said_in_tasks -> test_a_crowded_schedule_says_its_slides_in_tasks_and_leaves_none_off), schedule_page (page half of test_a_crowded_schedule_says_one_swimlane...), schedule_words (api half of ..._names_them_by_unique_id; left_off_sentences [timeline|compare|workbook-notes]; TABLE -_left_off_notices; legend_chips_note never:)
- R-31 wording fell to the census: "Print makes one sheet of paper per slide" = a SHEET word (test_no_other_function_wrote... charged _export_section) -> "Print makes a page for each slide".
- schedule_words on build: "110 passed in 28.40s"; same file on H copy: "7 failed, 103 passed" (every re-pinned case red: TABLE (_left_off_notices typed missing), names_them_by_unique_id, [deck-sentence], [panel-and-deck-sentence], left_off_sentences[timeline|compare] KeyError pages, excel_session KeyError pages). [workbook-notes] green at H (its claim is Px's workbook; only its witness moved to the old seam).
  census control (test_the_census_sees...): named set loses size_notes, _timeline.draw (red on build, printed: "Extra items in the right set"); LIST_WORDS control reads the 4 left-off phrases from the OLD seam + left_off_block (red on build without: 4 phrases unfound).
- R-35 assertion placed in deck_studio compare case (cap130 pair: each of 3 parts' summary == ['unchanged 130 · no slip']); W crowded pair has NO split lane (continued all []), printed.
- surface_uid re-pins: build "3 passed"; H "3 failed" (KeyError pages; mutation AttributeError onepager_deck). schedule_card: build 1 passed; H KeyError pages. schedule_page: build 1 passed; H "['This schedu... one-pagers.'] == []".
- deck_browser on build: "11 passed in 16.56s" (PageDown body: never prevented; the page's own scroll is animated -> wait_for_function scrollTop>0; probe pgdn.py: H main scrollTop 599, build 346 after PageDown from body).
- deck_browser on H copy: "11 failed in 279.91s" (K=1 census tests: KeyError 'pages' at H — the census literals are H's own P10 print and MATCH on the build; others: #lsPager never appears).
- mutant base copy scratch/Pb/b (src tests tools lodestar pyproject, no intake); runner probes/mutate.py (apply once, run, restore).
- lodestar page_space_browser (R-34 re-pin) build: "76 passed in 284.15s". H's OLD test on build code (scratch b): "2 failed, 6 passed" — [compare-dense] compare-005-…, [timeline-dense] timeline-005-… (critic GAP 1 CONFIRMED). NEW test on H: 8 passed (H's old seam draws dense on ONE slide below 5.0 pt — the union claim holds there too; the claim's red is the old test on the build).
- MUTANTS (scratch b, probes/mutate.py, restored):
  M3 lanes from page 1 -> "20 swimlanes ... on 2 slides" FAILED test_the_headline_and_the_hud_count_the_deck
  M4 count from notes -> "Logic links not drawn — 2 of 3" FAILED test_links_...[timeline] and [compare]
  M1 pager at K=1 (JS) -> elements 598/882 pager 1 FAILED test_one_slide_has_no_pager_and_the_old_dom[both]
  M2 print sheets inside the fixed zone (JS) -> marks invisible FAILED test_print_gives_every_page_its_own_marked_sheet[cap130|s120]
  M6 (R-30) legend_chips_note handed a schedule doc -> "was handed a schedule document" FAILED [reports.onepager.legend_chips_note]; and H's HELPER entry on the build: "the census never reached reports.onepager.legend_chips_note"
  M5 running (assumed without doc.notes)
- M5 (assumed without doc.notes) FIRST run SURVIVED: "1 passed in 71.35s" — q5: 186 K=1 cases with document notes, ALL Compare; no Timeline list of the population carries doc.notes. FIX: the K=1 test adds a hand-built noted list (finish before start) with H's digest 09f7d9dfdf301b49 (q6.py on H). Re-running M5.
- deck_studio build GREEN: 13 passed in 88.83s (K=1 test 68.51s). M5 rerun RED: [('noted', 'e76c9f891d300ce8', '09f7d9dfdf301b49')]
- RENDERS (9: 8 of render.py + 1 tall re-shot, the 900-px Dark crop hid the pager under the fixed status bar) in scratch/Pb/shots/. LOOKED:
  * s120-dark-p1-tall.png: "‹ Slide 1 of 2 ›" under the slide, off it, legible; ‹ dimmed; headline "3 swimlanes, 22 milestones and 98 activities on 2 slides".
  * s120-bright-p2.png: page 2 (Lane Propulsion 2, Lane Structures 3 …) painted, "Slide 2 of 2", › dimmed.
  * s120-print-2.png: sheet 2 — CUI strip top and bottom, slide 2 of 2 whole, white ground; NO source line (R-32 STOPPED).
  NOT looked (UNVERIFIED by eye): contrast/console p2, print-1, shaded-bright-p3, example-dark-k1.
- WEIGHT (R-28; instrumented copy of test_an_answer_for_the_largest_pair_stays_within_its_bound, SSI pair, load ~1.8):
  untraced  BUILD: page 1,067,777 B; form swap 0.045 s; /api/state 1,998,050 B (pages 15); /api/swap 5.953 s, 2,292,761 B
            H:     page 1,349,436 B; form swap 0.068 s; /api/state 1,041,150 B;            /api/swap 2.363 s, 1,343,723 B
  --cov     BUILD: form swap 0.087 s; /api/swap 14.781 s.   H: form swap 0.091 s; /api/swap 6.985 s.
  The test's swap (the FORM route, 303) stays ~0.09 s < 4.0 s under --cov: no STOP by R-28's letter. FINDING: the studio's live /api/swap on the SSI pair is 5.95 s untraced (H 2.36); profile (swapprof.py): compare deck K 15 = 4.11 s (old layout 1.86 s), studio_state rest 1.12 s. Deck cost is Pa's builder; the weight test does not time the /api path. Not bounded by any test.
- py3.10 probe (scratch pyz built from my tree by build_lodestar.build(), worktree pyz untouched): 3.10.20 keys tail ['pages','continued','more','regions'] K 3; takeaway '... on 3 slides'; notices [assumed]; boot has pages False
- GATE (build): ruff check . "All checks passed!"; ruff format --check . "1974 files already formatted"; mypy "no issues found in 195 source files"; bandit exit 0; node --check lodestar_studio.js ok.
- MUST-HOLD batch 1 (one file at a time, mh1.out): record_2_2 22 passed (TRIPWIRE OK); studio_api 27; change_log_complete 6; restore_api 15; studio_schedule_controls 51; data_date 1; page_hygiene 13; schedule 28; bounds 12; schedule_actions 44; schedule_card 24; surface_uid 26; schedule_page 539; launch 5; unique_id 5; review_findings 29; reports schedule_tables 15; summary_fit 5; web matching_notice 18; axis_titles 35 passed 3 skipped; monolith 88; terminal_catch 8; accessibility 12; dd_line_ledger 36; r11_panel 25; bar_drill 6; presentation_fixes 5; no_inline_event_handlers 7; scoped_population 7; audit tst 12 xfailed; audit doc 1 passed 16 xfailed.
- batch 2 running (browser files, server, pyz, py310, guards, installer).
- MUST-HOLD batch 2 (mh2.out): studio_browser 80 passed (K=1 print pins HOLD, unmoved: R-32 STOPPED); frame_browser 49; glyph_table_browser 19; progress_browser 45; page_hygiene_browser 9; schedule_card_browser 13; schedule_page_browser 162 (the hang did not occur); launch_browser 14; server 197; py310 11; guards: all 17 files green (round_site_ledger 3, precommit 179, intake_manifest 12, loopback 102+2 skipped …).
  EXPECTED lockstep reds, REBUILD NEEDED: test_lodestar_pyz.py 2 failed (test_committed_pyz_is_byte_identical_to_a_fresh_build, test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim; members: lodestar/server.py, web/lodestar_studio.py, static/lodestar_studio.css, static/lodestar_studio.js); installer test_embedded_wheel_is_in_lockstep_with_the_source_tree 1 failed.
- axis_titles "35 passed, 3 skipped" on H too (baseline).
- batch 3 running: reports test_onepager_deck_layout / _exports / test_onepager_deck.
- batch 3: reports test_onepager_deck_layout 23 passed (296 s); deck_exports 30 passed; test_onepager_deck 48 passed (437 s).
- RETURN written: notes/Pb-RETURN.md (status PARTLY: R-32 STOPPED). No process left running. DONE 15:08Z.
