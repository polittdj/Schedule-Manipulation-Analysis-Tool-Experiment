# Pq notes (G4, session 12, A178) — builder
13:32Z start. wt/Pq HEAD d20f393d76d5 (verified). Read: _COMMON-R3, A178 rulings, A177, A176, brief Pq.md, ATK-Pq-RETURN, G4-CRITIC-RETURN.
## Plan (amended by rulings)
- R-28: #opPages/#opcPages = whole deck_json at K>=2 only.
- R-29: links not drawn N of M; drawn from deck_links.
- R-30: keep left_off_block/left_off_notice (dead, recorded).
- R-31: read-me K>=2 "What you see is one slide of the K:"; aria "Logic links on these slides" K>=2 (test K2+K1); links_form words true at every K — FIRST prove links_form not rendered by LODESTAR studio.
- R-33: notice opDeckNote/opcDeckNote 'notice ok' role=status, ONE constant.
- R-34: dense browser pins granted (3 cases).
- R-36: ATK-Pq 01..05,07 accepted; critic 3,4,5,7. mutant cap 6.
## QC-3 assumptions (13:50Z), each attacked by an executed check on the UNCHANGED worktree
A1 onepager_deck None <=> onepager_layout None (empty / window-empty / loaded), both programs.
A2 K=1: layout_json(deck.pages[0]) == layout_json(old) except the 5 AT_THE_FLOOR (census, whole population).
A3 K=1: deck_lanes(deck) == len(old.lanes) (headline equal at K=1).
A4 K=1: deck_link_notes == old.link_notes and deck_links == old.links (links_list equal at K=1); links-not-drawn count == notes count at K=1.
A5 links_form is not rendered by LODESTAR's studio (grep: only the two POLARIS² bodies call it; studio has its own lsLinkForm) + probe.
A6 deck_notes(deck) == old notes minus left-off lead/names at K=1 (so 'Read with an assumption' unchanged at K=1).
A7 the new constant / words carry no _STEM word (census).
A8 the five P4 pins go red under the build, nothing else in the twelve.
A9 compare-068 & timeline-005/006: union of pages' items (kind item, lane bare) == pop.expect items, each once.
A10 dense browser cases: page 1 judged against page-1 expect clean; hue planted for ink mutant drawn on page 1.
P3 re-run (p2_page.py, 6 cases): reproduced the brief's lines (timeline-005 K2 [58,52]; -006 K2 64 drawn, left-off 5, lanes 38 vs 35; -017 deck drawn 1 notes 2; compare-068 K3 [35,30,32] old left-off 26).
- 14:00Z q1_census.py (H, page dates): K {1:531,2:97,3:20}; K=1 blob diff 5 = AT_THE_FLOOR (timeline-228, compare-030/066/084/282); lanes 0; links 0; link_notes 0; notes_vs_links_K1 0; notes diff 1 (compare-030); union mismatches 0 of no-risk K>=2. A2 A3 A4 SURVIVED; A6 survived except compare-030 (its 4.6-pt note, ATK-Pq-03); A9 SURVIVED (all no-risk K>=2). 106.5 s
- 14:05Z q2_a1_a5.py: A1 SURVIVED (empty/loaded/window-empty, + compare one-list: layout None == deck None each); A5 SURVIVED (studio /onepager carries lsLinkForm, not 'every link you add', no opLinkForm/op-link-form; /onepager-compare same)
- 14:20Z BUILT src edits (onepager.py, onepager_compare.py); ruff/format clean on both
## Times corrected: the "14:xx" stamps above were wrong; date -u read 13:41Z at the first green run.
## NEW test file tests/web/test_onepager_deck_page.py (12 cases)
- GREEN build: `PYTHONPATH=wt/Pq/src:tests python -u -m pytest tests/web/test_onepager_deck_page.py -q -p no:cacheprovider` -> "12 passed in 23.20s" (K=1 judged: timeline 17, compare 13; pages [58,52] rows 110; [35,30,32] rows 97; lanes 38 ms 29 acts 40)
- RED H (scratch/Pq/h = git archive d20f393d + test copied; import printed under scratch/Pq/h): "10 failed, 2 passed in 21.94s" — the 2 green = K=1 control x2 (green at H by design; teeth = M2). Reds by right reason: floor blob != deck; no #opPages/#opcPages; opLeftOff; headline 'on 2 slides' absent; link listing marked 0; no DeckNote x2; law1 pages None.
## surface_uid re-pins (renamed: names lied) — GREEN build "29 passed in 7.56s"; RED H copy "3 failed, 26 passed in 6.77s" (the three by name: opPages missing / opLeftOff present / assumption read False)
  old -> new: test_rows_a_full_slide_leaves_off_are_named_in_a_warning_of_their_own -> test_a_list_a_full_slide_cannot_hold_is_drawn_whole_over_the_pages_with_no_left_off_notice
  test_the_compare_page_names_its_left_off_rows_too -> test_the_compare_page_draws_every_compared_row_over_its_pages_too
  test_mutation_without_the_notice_the_left_off_rows_are_filed_as_an_assumption -> test_mutation_a_page_laid_out_from_the_old_slide_leaves_rows_off_and_files_them_as_assumed (patch re-aimed: page_timeline.onepager_deck -> the old slide as a 1-page Deck; ATK-Pq-05)
## change_log re-pins — GREEN build '12 passed in 4.10s'; RED H copy '2 failed, 10 passed in 4.42s' (mutation DID NOT RAISE; over_capacity 'no #opcPages'). over_capacity kept its name (still true); mutation re-aimed build_compare_layout -> build_compare_deck (per call site).
## R-34 dense browser re-pins (tests/web/test_onepager_page_space_browser.py) — 13:50Z
- q6 browser probe (build, daylight): dense compare page 1 paints inside texts on hues 3,4 only; var(--panel) mutant names 0 (white = their token); var(--ink) names lane-3 3.28:1, lane-4 2.38:1. No subject draws hue 5 inside text on page 1 -> the amber/panel G19 case cannot be judged on slide 1 until Pj's pager (FINDING for Pj: restore ("daylight","dense","var(--panel)",5) on slide 2).
- test_the_page_as_painted_keeps_the_slide: K>=2 branch (page 1 == pages[0], union == case rows each once, page-1 Expect) + NEW floor line label_pt >= 5.0 (every subject). First version was GREEN at H (H draws dense on one slide, nothing left off) -> added the 5.0 floor: RED H copy "2 failed, 6 passed" ([compare-dense] 4.2, [timeline-dense] 4.09); GREEN build "8 passed in 10.57s".
- ink twin [daylight-dense-var(--panel)-5] -> [daylight-dense-var(--ink)-4]: green at H AND build (the claim holds on both: lane 4 is on H's one slide too); teeth: scratch copy with the plant removed -> "2 failed" AssertionError: [] by name (both ids).
## MUTANTS (6, cap R-36; copies scratch/Pq/m1..m6 = archive d20f393d + build.diff + one edit; import printed under each) — mutants.out
- M1 #opData from onepager_layout (old slide) -> 3 failed: five_at_the_floor, carries_every_page[timeline-005], nothing_is_left_off[timeline]
- M2 pages blob at K=1 -> 3 failed: fits_one_slide[timeline], [compare], five_at_the_floor
- M3 header counts notes -> 1 failed: link_listing_reads_the_deck ('1 of 2' absent: '2 of 2')
- M4 lanes=len(lay.lanes) (R-27's 'lanes from page 1') -> 1 failed: headline_counts_the_deck
- M5 pages blob without '<' escape -> 1 failed: law_1 — first by JSONDecodeError; test reordered so the element count is read first -> AssertionError (27, 22)
- M6 aria-label always 'this slide' -> 1 failed: link_listing_reads_the_deck
- 13:55Z gate: ruff . clean; format . '1973 files already formatted'; mypy 'no issues in 195'; bandit exit 0. 3.10 probe (scratch pyz built in scratch/Pq/b, never the worktree's): timeline/compare 6 rows -> no pages blob, no DeckNote, 'What you see is the slide:'; 130 rows -> 3 pages, DeckNote, 'one slide of the 3:', no opLeftOff.
- 13:55Z twelve POLARIS² files: 91+12+18+7+14+41+18+10+46+29+11+16 = 313 passed (each file green); deck_page 12 passed
- 13:58Z FOUND by grep-run: tests/reports/test_onepager_links_resume.py::test_the_three_item_page_body_never_shows_the_crowding_note red ('not drawn' in my links_form words) -> reworded to 'any other link is named under the slide, with the reason' (keeps that guard meaningful): '29 passed in 12.18s'
- 14:07Z log_counts 13 passed; painters 100 passed; deck_exports 30 passed; deck_layout 23 passed (321 s); painters_render 46 passed
- 14:15Z tests/reports/test_onepager_deck.py 48 passed (459 s)
- 14:21Z browser: browser 4 passed; caption 2 failed [3]/[40] (env-only: same on H copy '2 failed, 1 passed'); compare_browser 9; links_browser 45; page_space_browser 42 passed (303 s)
- 14:23Z guards: all 17 files green (loopback 102 passed 2 skipped); installer test_installers.py 1 failed test_embedded_wheel_is_in_lockstep_with_the_source_tree (REBUILD NEEDED, expected); tests/lodestar/test_lodestar_pyz.py 2 failed (byte_identical, members verbatim: REBUILD NEEDED, expected), 34 passed. no new round(.
- 14:26Z final gate: ruff/format/mypy clean, bandit 0; deck_page final on H copy '10 failed, 2 passed in 20.32s'; twelve+deck_page+gantt green after reword; lodestar_server 197 passed
