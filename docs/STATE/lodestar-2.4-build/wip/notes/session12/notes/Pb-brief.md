# Pb-brief notes (A178 session 12)
- 12:36Z start; tree copy made at scratch/Pb-brief/t from d20f393d
- import printed: .../scratch/Pb-brief/t/src/schedule_forensics/__init__.py ; M HEAD d20f393d76d5
- read whole: _COMMON-R3, A176, A177 rulings, PLAN-R, Px.md, D2p.md, P-PLAN b.3-b.12,(f),(h), older Pb.md; Pa.md parts; Px-builder RETURN, CARRY-G3, G3-CRITIC
- anchors found (by name): lodestar_studio.py timeline_model/compare_model (onepager_layout/onepager_compare_layout calls), _left_off_notices, _left_off_titled, _link_notices, _layout_blob, studio_state ("layout", links "drawn" from lay.links!), PageModel; HUD SWIMLANES len(lay.lanes)
  server.py _preview (out = {"page","layout","dataDate"}), /api/state -> _studio; JS paintSlide/openFull/printSlide/paintMarks/keydown/previewToday; CSS print block (.ls-root fixed, .ls-print-zone fixed)
- p1_k.py printed: small timeline K=1 page1==old True; cap130 timeline K=3 [45,45,40] old.left_off=15, takeaway "1 swimlanes, 0 milestones and 130 activities on one slide"; notices left-off:Rows left off the slide — 15; cap130 compare K=3 same.
- p2_k1.py (206 s) printed: cases 761 {population 648, deck23 49, d2b 33, schedule 31}; K census {'1': 597, '>=2': 164};
  K=1 DIFFERS layout_json 5 (= AT_THE_FLOOR five); deck_notes==old.notes 1 ['compare-030-…']; deck_lanes, deck_link_notes, deck_links, continued/more empty, old.left_off empty: ALL equal at K=1.
  schedule K>=2: schedule-120-tasks-3-lanes-6-extras K=4; -1-lanes-2-extras K=2; timeline-005 K=2.
- proxy (scratch/Pb-brief/proxy, probes/proxy_edit.py): models on deck, pages/continued/more, deck notes/link notes/links/lanes; preview pages.
- p3_dump/p3_diff (95 cases, H vs proxy): {'K=1': 76, 'K=1 byte-equal but new keys': 71}; K=1 MOVES layout 5 (AT_THE_FLOOR), notices 1 + regions.main 1 (compare-030);
  K>=2 19 cases: c3-ssi-compare-window K=30 (!); schedule-120-* moves takeaway/sub; compare-276-many-lanes+links moves links + regions.rail ("drawn").
- proxy runs: surface_uid "3 failed, 23 passed" (left_off warning [timeline]/[compare] + its mutation twin); schedule_card "1 failed, 23 passed" (test_the_left_off_lead_of_a_schedule_slide_is_said_in_tasks: density[0] in shown);
  schedule_page "2 failed, 537 passed" (test_a_crowded_schedule_says_one_swimlane…: len(said)==1 got []; test_an_answer_for_the_largest_pair_stays_within_its_bound: "2,298,498 B > 2,000,000 B");
  change_log_complete 6 passed; studio_api 27 passed.
- weight.py: H page 1,349,436 B (lsState 417,274; layout 273,592); proxy page 2,298,498 B (lsState 1,419,837; layout 95,057; pages K=15 1,230,733 B). Swap bound held on proxy (test body ran to end with bytes bound lifted).
- proxy: schedule_words "9 failed, 102 passed" (names in brief); restore_api 15, studio_schedule_controls 51, data_date 1, page_hygiene 13, schedule 28, bounds 12, schedule_actions 44, onepager_schedule_tables 15, matching_notice 18 passed; server (intake symlinked) 197 passed.
- p5_browser.py at H: painter paints cap130 page 2/3 (45 items -> 45 [data-key], sub "· slide 2 of 3", "Flight (continued)") and 3/3; s120 pages 2/4, 4/4 (39, 40); pageerrors [];
  PB-03: inside fixed zone DOM svg 3 -> sheets Letter 1 A4 1; normal-flow twin 3 -> Letter 3 A4 3. shots/H-paint-*.png
- p5b: Px's _shaded_schedule deck K 3, shaded task page 3: painted spans 1 marks 1 pageerrors [] (H painter).
- p6_links: cap130+_LINKS: deck_link_notes 2 (both ends of the ONE cross-page link); proxy notice "Logic links not drawn — 2 of 3" but drawn flags [False, True, True] => 1 not drawn: COUNT DEFECT if notes counted (NUMBERS). H flags [False, True, False].
  timeline-006-many-lanes K2 deck_lanes 38 page1 lanes 20 old 35: H takeaway "35 swimlanes … on one slide", proxy "38 swimlanes … on 2 slides"; HUD 35 -> 38.
- p7: page.pdf() fires beforeprint 1 / afterprint 1 (matchMedia print changes 2).
- p7b: K=3 container BUILT in a beforeprint listener (normal flow, .ls-root display:none via body.ls-paged), removed on afterprint: sheets Letter 3 A4 3, gone after; twin not built: Letter 1 A4 1.
- p3 determinism: H run1 vs run2 digests equal 95 of 95; K=1 proxy==H digests 71 of 76 (the 5 = AT_THE_FLOOR).
- p8_dom (H, example loaded, outside #lsSlide/#lsToasts): /onepager elements 594 ids 92 sha 769628da7e5ba64a svg 143; /onepager-compare 878 / 99 / ccbc287568f5ab48 / 194; no pager, no printPages.
- weight finding: test_an_answer_for_the_largest_pair_stays_within_its_bound red on proxy (2,298,498 B > 2,000,000; K=15 pages 1,230,733 B).
- Pq sibling (Pq-brief-RETURN): Compare slide_sentences unchanged (no K); link count trap same (Q-Pq2); census: Pq keeps left_off_block (no Pb TABLE edit) by default.
- NEXT: write brief G4/Pb.md + RETURN.
- 13:0xZ writing brief. Decisions: Q-Pb1 pages at K=1 (LP8 default include); Q-Pb2 weight bound (default: pages out of HTML boot block); Q-Pb3 delete _left_off_notices/_titled; Q-Pb4 link count = links not drawn; Q-Pb5 words; Q-Pb6 LAW1 source line not printed at H.
- 13:1xZ brief written: planR/briefs/G4/Pb.md (<=22,528 B). NEXT: RETURN file + handback.
- 13:05Z RETURN written; done. No background runs alive.
