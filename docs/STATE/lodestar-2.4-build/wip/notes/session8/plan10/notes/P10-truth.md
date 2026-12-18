# P10-truth notes (attacker of PLAN-10, lens truth)
started: (see date below)
## status
- read COMMON-S8, D2-attack brief. Next: PLAN-10, CONTRACT rulings 19-28.
- scratch tree: $B/scratch/P10-truth/tree = git archive 2ba98ec3; import proven -> .../P10-truth/tree/src/schedule_forensics/__init__.py
- (1) r24 census: `cd $S/tree; PYTHONPATH=$PWD/src python -u ../probes/r24_census.py ../../D3-plan/xml2/ltf{1,2}.xml`
  ltf1: status 2025-02-07 17:00; tasks(non-summary,non-ms) 0<%<100: 108; Stop absent 0; before start 0; after finish 0; Stop ON start day 1 (UID 4593: plan draws NO finished part); Stop AFTER status date 3 (5505, 4616, 1489); stop==walk date 86, differ 22: Stop later >30d 14, 6-30d 4, 1-5d 2, earlier 1-5d 2; diffs days [-3,-3,1,2,9,14,16,28,31,42,44,56,57,60,85,99,101,106,106,164,182,290]; walk after status 2; 162 in-progress summaries (plan: none drawn)
  ltf2: status 2025-03-10 17:00; 92; same diff profile; Stop on start day 1 (4593); after status 0.
- (1b) hand-built: `cd $S/tree; PYTHONPATH=$PWD/src python -u ../probes/r24_false.py $PWD` (plan b.2 transcribed):
  one-day 50% -> shaded 1.0 (whole bar); 10-day 90% Stop on last day 13:00 -> 1.0; 5-day 20% Stop first day 17:00 -> None;
  60% Stop Wed (status Mon) -> 0.5 and past status date; Stop after finish 40% -> 1.0; no Stop -> None; summary -> None; 100% no AF -> 1.0
  real: ltf1 3 tasks Stop after status (5505 99% Stop 2/13, 4616 99% 2/13, 1489 95% 2/10; status 2/7); 4593 (1%) Stop on start day both files -> nothing drawn.
- p_sub (r28): subtitle length 0..260 + ' · Slide 1 of 2'/' · Slide 10 of 12' -> capacity 59 always (fit_header shrinks): HELD
- p_risk (r28): `cd $S/r28; PYTHONPATH=$PWD/src python -u ../probes/p_risk.py` -> risk R1 (lane "Lane A") placed in lane index 0 (Lane A's band, with items); at capacity (30 A + 60 B + risk): left_off 33 incl 'risk: Lane A · Risk one (2/3/27, row 2)' and risk not drawn. => plan b.3 "risks last" vs P1 "a lane never jumps a slide"/(d) slide_order "a lane spans CONSECUTIVE slides": contradiction when a risk's lane is not the last lane; (d) slide_missing names "the selected set" — risks unnamed.
- r28 (no switch) + tree tests: test_record_2_2 + 11 non-browser tests/web/test_onepager_*.py -> '240 passed in 43.72s' => the 'switch tripwire' (plan HOW TO RUN) does not see ruling 28 on the shared path
- (5) p_polaris: POLARIS2 SessionState, 130 rows 3 lanes via web.onepager.onepager_layout. tree (= plan's paged=False): `drawn 111 left_off 19 row_h 3.63 label_pt 3.40`, subtitle '· 19 rows left off (does not fit one slide)', note 'does not fit one slide even at the smallest size: the last 19 rows ... left off'. r28 (no switch): `drawn 57 left_off 73 row_h 7.06 label_pt 5.00`, SAME sentence 'even at the smallest size' (now false: 5.0 is not the smallest).
- sfield: tree + `done_through: dt.date | None = None` as last OnePagerItem field -> test_record_2_2 `22 passed in 2.72s` (HELD; no red twin run)
- LAW1 read: record values rows = every doc.items (session_payload._list_record) -> pages add nothing to record (HELD, plan right). alt text lane = `lay.lanes[p.lane].name` (pptx.py _item_descr call) -> with plan's "(continued)" in the lane NAME, an alt-text restore (record gone, b.8) gets lane "X (continued)" as a separate lane. (READ, not executed)
- (2) p_greedy (r28, MY stand-in: fits = build_layout left_off empty; NOT the plan's code): `cd $S/r28; PYTHONPATH=$PWD/src python -u ../probes/p_greedy.py`
  [30,30,30,30] A(by lane) 4 slides vs B(fill) 3; [20,45,20,45] 4 vs 3; [58,2,58,2] 4 [58,2,58,2] vs 3; [40,40,40] 3 vs 3; [10]*12 3 vs 3; [30,30] 2 vs 2. union ok both (by construction).
  => plan row 16 (UNVERIFIED) REFUTED: lane-greedy needs MORE slides than "only if you have to"; O2's words omit it.
- LAW1 (READ): session_payload.py build_payload writes `_list_record` for ("prior", st.onepager_prior), ("current", ...) (line ~326) and `_list_record` writes `_values_row` for EVERY doc.items; S brief step 2 sets done_through on every item of every document -> PRIOR's Stop dates leave in the record (JSON + Excel restore sheet) though Compare draws CURRENT's only. Also dates leave for tasks whose finished part is NOT drawn (UID 4593 Stop on start day; windowed). Plan b.2 LAW-1 argument "the shading shows it on the slide's face anyway" does not cover these.
- tree baseline same 12 files: `240 passed in 46.07s` (== r28 240) -> eleven POLARIS2 files + record_2_2 are NOT a tripwire for ruling 28 leaking into the shared default; the 41 tests/reports tests are.
## NOT REACHED / UNVERIFIED
- Compare paging prototype (pairs, REMOVED, ghosts) — read only: CompareRow is one row with prior_lane (held by reading)
- n-slide writer bytes (no prototype exists); released readers' restore of a continued-lane deck; red twin for sfield
- my p_greedy is a stand-in, not the plan's build_slides
## STATUS: DONE, returning (date -u ~00:50Z)
