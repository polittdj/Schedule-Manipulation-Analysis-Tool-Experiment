# P10-revise notes (brief D2-revise.md read with changes: plan10, REVISION-10.md, D3-plan.md, <=4 operator Qs, HOW LONG)
- started (date -u above in session). Tree 2ba98ec3 READ-ONLY. Edit only $B/plan10/**.
## done
## in progress
- reading inputs
## next
- 00:52Z read COMMON-S8, D2-revise brief (mapped: plan9->plan10, REVISION-D2->REVISION-10, D2-plan->D3-plan), D3-plan brief, CONTRACT 19-28, PLAN-10 whole, P10-truth + P10-build notes.
- main tree HEAD 36466642 = 2ba98ec3 + 2 docs (git merge-base --is-ancestor ok; diff --stat 2 files under docs/…/session8).
- findings to rule: P10T-01..06, P10B-01(truth #7, eleven files not tripwire), truth #8 polaris, P10B-01..10 (build).
## EVIDENCE RE-RUN (my own)
- my tree: $S/tree = git archive 2ba98ec3; import -> .../P10-revise/tree/src/schedule_forensics/__init__.py
- ltf1.xml = "Large Test File.mpp" (WITH spaces): converted both into $S/xml; `diff <(grep -v CurrentDate space.xml) <(… ltf1.xml) | wc -l` -> 0; Large_Test_File.mpp -> 37828 (a DIFFERENT file: sha 25a75124… vs 96ceb7d1…)
- T-01/T-02 census (truth's r24_census.py on my tree): ltf1 status 2025-02-07 17:00; task n 108; Stop AFTER status 3 (5505,4616,1489); onstart [4593]; onfinish []; stop==walk date 86 / instant 86; diffs list as truth. ltf2: 92; 70; 0 after status.
- T-01 r24_false.py on my tree: UID1 one-day 50% -> fraction 1.0; UID2 90% Stop last day 13:00 -> 1.0; UID3 20% Stop first day -> None; UID5 Stop after finish 40% -> 1.0. REPRODUCED.
- MY probe p_frac.py (instant rule frac=(Stop-Start)/(Finish-Start)): hand UID1 0.4444, UID2 0.9853, UID3 0.0857, UID4 0.5429, UID5 1.0 (Stop after finish, hand-made), UID6 None, UID9 (Stop==Start) None.
  real ltf1: 108 tasks; Stop<=Start 0; Stop>=Finish 0; frac min 0.0026 max 0.9963; UID 4593 start 2025-02-07 08:00 Stop 2025-02-07 17:00 1% frac 0.0026; UID 6997 start 2024-11-01 08:00 finish 2025-03-14 17:00 Stop 2025-02-07 17:00 51% frac 0.7376. ltf2: 92; min 0.0023 max 0.956.
- OnePagerItem.start/finish are dt.date (READ) -> the instant rule needs the fraction computed where the task's instants are (lodestar_schedule.document).
- T-03 p_risk.py on D3-plan/r28: `risk placed key R1 lane index 0 y 282.2`; `risk in left_off: ['risk: Lane A · Risk one (2/3/27, row 2)']` REPRODUCED.
- T-04 p_greedy.py on r28: [30x4] A 4 vs B 3; [20,45,20,45] 4 vs 3; [58,2,58,2] 4 vs 3; [40x3] 3/3; [10x12] 3/3; [30,30] 2/2. REPRODUCED.
- T-05 READ session_payload.py: line ~326 `for slot, doc in (("prior", …), ("current", …))`; `_list_record` `rec["values"] = [_values_row(it, keys) for it in doc.items]` CONFIRMED.
- T-06 READ pptx.py `_item_descr(` … `lane=lay.lanes[p.lane].name` CONFIRMED (not executed).
- truth #7: r28 + test_record_2_2 + 11 tests/web/test_onepager_*.py (non-browser) -> `240 passed in 43.08s` CONFIRMED (not a tripwire for ruling 28).
- B-01: build's m5 (onepager_actions._left_off_notes -> []) `-k "left_off_sentences or leaves_tasks_off"` -> `2 failed, 2 passed, 106 deselected in 19.99s` (named). CONFIRMED.
- B-02: build's m6 (`if True:` in lodestar_studio._left_off_notices) `test_lodestar_surface_uid.py -k left_off` -> `2 failed, 1 passed` [timeline]/[compare]; my tree `3 passed, 23 deselected in 2.60s`. CONFIRMED.
- LODESTAR left-off test files (grep -rlE "left_off|left off|LEFT_OFF|rows left|leaves_tasks_off"): change_log_complete, page_space_browser, schedule_actions, schedule_card, schedule_page, schedule_words, studio_api, surface_uid (tests/lodestar) + tests/reports/test_deck_fallback_schedule.py.
- B-03: READ css @media print `.ls-root{position:fixed;inset:0;…overflow:hidden}`, `.ls-print-zone{position:fixed;inset:0;…}`; tests test_print_is_the_slide_alone…, test_mutation_a_frame_left_in_the_print_flow_prints_two_sheets (adds `.ls-root{position:static!important}`), test_full_screen_opens_and_closes. Render NOT re-run by me.
- B-04: READ js `$("lsSlide")` paintSlide, closest("#lsSlide svg") x2, querySelector("#lsSlide svg"); py `drawn = {… model.layout.links …}`. CONFIRMED by grep.
- B-05 lane_colour.py on my tree: whole `('C',2,2)`; subset `('C',0,0)` CONFIRMED.
- B-06 bound54.py: short `fits at READABLE: True`; long lane names (86-char LONG) `label 4.60 … False` CONFIRMED.
- B-08 READ scene(): `shown = all_items[: min(k, len(all_items))]`, `risks_in = all_risks[: max(0, k - len(all_items))]` CONFIRMED.
- B-10: "items left off are named" at DEMOS ("window" demo), TOUR at its own tuple CONFIRMED; pptx `<Slides>1</Slides>` CONFIRMED; `_from_shapes` "past what one slide holds" + test_deck_fallback_schedule `_TASKS_OFF`/`_ROWS_OFF` CONFIRMED; subtitle_for in reports/onepager.py (P1 owns it).
## RULINGS (drafting)
- T-01 ACCEPTED: instant fraction. NEW NAMES: W `done_through(...) -> dt.datetime|None` (instant), W `done_part(task, schedule, rule) -> float|None` = round((done_through-Start)/(Finish-Start),6) clamped (0,1]; <=0 -> None; >=100% -> 1.0. `OnePagerItem.done_part` (P1a adds field), record cell 12 "Done part" (repr). progress_x = a + done_part*(b-a) on the uncut bar, clamped to drawn, None if <= drawn[0]. Q8 replaced.
- T-02 ACCEPTED (note + oracle must not fault shading past the today line).
- T-03 ACCEPTED: risk rides with its lane (lane's LAST slide); union covers risk keys.
- T-04 ACCEPTED: hybrid split = fewest slides (fill), lanes whole when that costs no slide. O2 reworded.
- T-05 ACCEPTED IN PART: b.2's LAW-1 sentence false -> corrected; default stays (travels like Percent), Q6 reworded truthfully.
- T-06 ACCEPTED: continuation is a Lane flag (`Lane.continued`, ADDED_2_5_LANES, written only when True), alt text plain name; restore test (P5).
- truth#7 ACCEPTED: tripwire = the 41 tests/reports (in regression set) + a default-flip mutant; eleven files stay as POLARIS² regression.
- B-01/B-02 ACCEPTED: the switch-on sub-stage (P5) owns every LODESTAR left-off test file (8 + deck_fallback).
- B-03 ACCEPTED (by READ; render not re-run): P6c owns print CSS redesign + print/fullscreen tests.
- B-04..B-08 ACCEPTED. B-09 ACCEPTED: P1->P1a/b/c, D2a'->D2a1/D2a2, P6->P6a/b/c. B-10 ACCEPTED (each item).
- NEW GROUPS: G1 P1a‖W‖D2t; G2 P1b‖S; G3 P1c‖P2; G4 P3‖P4o‖D2a1; G5 P5‖D2a2; G6 D2b'‖D2c‖P6a; G7 P6b‖D2p; G8 P6c; G9 D2e'. 19 sub-stages.
## NEXT: write briefs (new P1a P1b P1c D2a1 D2a2 P6a P6b P6c; edit _COMMON W S P2 P3 P4o P5 D2b D2c D2p D2e), then PLAN-10 edits, then REVISION-10.md.
- 01:2xZ briefs written: P1a P1b P1c P6a P6b P6c D2a1 D2a2 (new); _COMMON W S P2 P3 P4o P5 D2b D2c D2p D2e D2t edited; P1/P6/D2a marked superseded/split. NEXT: grep shared files per group; PLAN-10 edits; REVISION-10.
- 01:08Z PLAN-10 rewritten (b.2-b.10, c, d, e rows 16-22, f, g, h, HOW TO RUN, HOW LONG). NEXT: REVISION-10.md, final greps.
- 01:09Z REVISION-10.md written (18 findings: 17 accepted, 1 in part (T-05), 0 refuted; lead Q1-Q12; operator O1-O4 + ruling-28 statement; HOW LONG; UNVERIFIED).
## STATUS: DONE. Nothing running. No repo edits, no git writes. Return delivered via handback.
