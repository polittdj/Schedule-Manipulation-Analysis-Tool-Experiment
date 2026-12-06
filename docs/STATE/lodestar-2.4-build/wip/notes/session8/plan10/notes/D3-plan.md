# D3-plan notes (planner for plan10). Started 2026-12-06 00:02Z (date -u).
Predecessor: stopped after 3 min; left $B/scratch/D3-plan/t = git archive of 2ba98ec3 (src tests tools pyproject lodestar); no notes.
Main tree head 36466642 = 2ba98ec3 + planning docs only (git diff --stat: docs only).
## Done
## In progress
- reading inputs
## Next step
## UNVERIFIED
- $S/tree = fresh `git archive 2ba98ec3 src tests tools pyproject.toml lodestar` (identical to predecessor's t: diff -rq empty).
  import proven: `cd $S/tree; PYTHONPATH=$PWD/src python -c "import schedule_forensics as s; print(s.__file__)"` -> .../D3-plan/tree/src/schedule_forensics/__init__.py
- READ: COMMON-S8, brief, CONTRACT ask + rulings 1-5, 19-28, D6, D7, G34, G35, G38, G43, G49, G50, R-L1(head); both maps10; plan9 D2-PLAN whole, REVISION-D2; S8-lead lessons.
- READ code: onepager.py FLOORS=((7.0,5.0),(6.0,4.6),(5.5,4.2)) EMERGENCY=(3.6,3.4); fit_rows; size_notes (Dense: row_h<7.0; Extremely: row_h<5.5); settle_capacity; frame_lanes; emergency_gutter; NAME_FLOOR,NAME_MIN=6.0,4.5
## STEP 1 re-runs
- capacity: `cd $S/tree; PYTHONPATH=$PWD/src python -u ../probes/p_cap.py` -> `lanes=1 fits 115 (row_h 3.62 label 3.40)`, `lanes=1 largest n with row_h>=7.0: 59 (label 5.00)`, `lanes=6 fits 105`, `lanes=6 largest n with row_h>=7.0: 54 (label 5.00)`
- released readers: rel2/222.pyz (VERSION 2.2.2, sha 3e0a0898…, from `git show 92d64277:lodestar/LODESTAR.pyz`), rel2/240.pyz (2.4.0, 5dd622eb…, bb33bd23). two_slide_write.py (hand-made slide2 = copy of slide1) then py3.10 -I two_slide_read.py: both print `two payload b'{"probe": 1}' settings {'probe': 'slide'} items 4 error None notes ()` (one: items 2).
- real files re-converted to $S/xml2 (java MpxjToMspdi; differ from predecessor xml only in CurrentDate). p_stop.py:
  ltf1: `'partial': 108, 'partial has Stop': 108, 'partial start<=Stop<=finish': 108, 'done Stop==finish': 699/699, 'zero% with Stop': 3, 'partial summary': 162, 'partial pct*len >1d from Stop': 74` ; walk `Stop==walk 86, Stop!=walk 22`; UID 6997 Stop 2025-02-07 17:00 walk 2024-12-09 17:00 pct*len 2025-01-08 08:30
  ltf2: partial 92, has Stop 92, start<=Stop<=finish 92, done 724/724, zero% w/ Stop 3, partial summary 164, pct*len>1d 92; walk 70/22.
  NOTE: my pct*len (datetime) >1d count on ltf1 is 74, map says 93 (map used D2's date-granular rule) — both "most"; map's 93 UNVERIFIED by me.
- RECORD: p_fmt4b.py (SimpleNamespace state, tests' _doc/_mspdi) -> `format 4 values widths [11]`; 2.2.2 and 2.4.0 (py3.10 -I, p_fmt4_read.py) on the 11- AND a hand-made 12-cell record: `PayloadError the record is format 4; this program reads formats 1 and 2` (both). Tree 2ba98ec3 schedule_from_record(item,'list','timeline',stub): 11 cells `restored items 2`; 12 cells `PayloadError a values row of the record's list schedule is wider than eleven cells`.
- schedule_slack._Ruler has offset() (instant->working minutes) but NO forward walk (read).
- POPULATION on 2ba98ec3 (pop28.py, 75 s): timeline 324 cases: label<5.0 50, row_h<7.0 46, left_off>0 18 (338 rows); compare 324: label<5.0 72, row_h<7.0 68, left_off>0 19 (340 rows); worst left_off 36 (drawn 61) timeline-104.
  odd28.py: 8 cases (4 tl: 053,161,210,228; 4 cmp: 066,084,095,282) have pitch >=7.0 but LABEL 4.6 (floor 2) -> "readable" must be defined by the LABEL (the pack at row 7.0/label 5.0), not by row_h; these 8 print no Dense sentence today (size_notes keys on row_h).
- r28 PROTOTYPE = $S/r28 (copy of tree + READABLE=FLOORS[0]; fit_rows ladder (READABLE,); its final check and emergency_gutter at READABLE). diff = 4 hunks.
  pop28.py on r28 (88 s): label<5.0 0/0; timeline left_off>0 47 (1323 rows), off>drawn 4; compare left_off>0 67 (2175 rows), off>drawn 8; worst timeline-107 103 off / 77 drawn.
- r28: test_record_2_2.py `22 passed in 3.38s`; RED twin r28m (LABEL_MAX 14->13): `5 failed, 17 passed` (incl. ...[compare-pdf], test_mutation_a_changed_attachment...)
- r28 batch A (9 report files) `23 failed, 233 passed, 1 skipped` -> names in $S/r28_batchA.txt
- r28 batch B (painters, page_space, onepager, compare, compare_repeats) `11 failed, 309 passed in 312.33s` -> $S/r28_batchB.txt
- r28 batch C date_runs `4 failed, 88 passed, 1 skipped in 178.02s` ($S/r28_batchC.txt); batch D (4 lodestar + 3 web) `2 failed, 216 passed`; batch E (schedule_page, studio_api) `1 failed, 565 passed`.
  TOTAL r28-alone moves in files run: 23+11+4+2+1 = 41. RELEASED pins among them: date_runs::test_switch_off_is_the_pinned_2_2_population (2.2.1 pristine digest) ; painters::test_with_the_dates_in_the_label_both_exports_are_mains_bytes[timeline-dense],[compare-dense] (_MAIN_BYTES = 2.2.1 @78685917). 2.4.0's six exports (test_record_2_2) HOLD.
## DESIGN DECISIONS so far
- ORDER: pages (layout/oracle/exporters) BEFORE the matching D2 sub-stage on the same file; D2's per-item code is not rewritten either way (outer loop vs per-item), but D2a/D2b tests written on a one-slide capacity (plan9 b.8 "left off as today") would be rewritten -> pages first.
- POLARIS2: switch `paged` (default False = today's bytes, FLOORS+EMERGENCY+left-off); LODESTAR passes True via its state (getattr seam). Under this design the 41 r28 moves in SHARED-default tests do NOT move; LODESTAR-path tests do.
- dense28.py: tree: tl Dense 11, Extremely 17, left-off sentence 18; cmp Dense 14, Extremely 35, left-off 19. r28: Dense 0, Extremely 0 (left-off sentence tl 47, cmp 67) -> under ruling 28 NO density sentence remains reachable.
- WALK p_walk.py (bisection on reports.schedule_slack._Ruler.offset, LODESTAR-carried code) vs engine.cpm._advance_wall (oracle): ltf1 `mine==engine 108, mine==Stop 86, mine!=Stop 22`; ltf2 `mine==engine 92, mine==Stop 70`; UID 6997 mine = engine = 2024-12-09 17:00, Stop 2025-02-07T17:00. Actual Duration parsed PTnHnMnS on all.
- p_one.py: one row at readable: 2000/6000-char task name fits (items 2, left_off 0); 3000-char lane fits; 8000-char lane name: `items 1 left_off 1` on tree AND r28 (forced) -> degenerate only.
## PLAN SHAPE (date -u 00:31Z) — 14 sub-stages, 7 groups:
 G1 P1 (paging core+Timeline) | D2t (KEPT) | W (walk+done_through rule in schedule_slack)
 G2 P2 (Compare paging) | S (done_through field + lodestar_schedule + record 12th cell)
 G3 P3 (pptx/pdf N slides) | P4o (oracle paging) | D2a' (CHANGED)
 G4 P5 (actions+server+/api/state) | D2b' (CHANGED) | D2c (KEPT)
 G5 P6 (studio page stacked/print/tour) ; G6 D2p (KEPT) ; G7 D2e (CHANGED: per slide) + archive
## NEXT: write $B/plan10/PLAN-10.md, then briefs.
- PLAN-10.md WRITTEN (00:33Z). Next: _COMMON-10.txt + 14 briefs.
- briefs written: _COMMON-10.txt, P1.md, W.md (00:35Z)
- briefs written: P2 S P3 P4o P5 P6 (00:37Z); next: plan9-derived D2t D2a' D2b' D2c D2p D2e
- all 14 briefs + _COMMON-10 written (00:38Z). Next: shared-file grep check; fix W '22 and 22' wording; final return.
- shared-file check: OWN blocks per group, uniq -d -> none in G1..G4 (G5-G7 single). W/PLAN wording on 22/22 softened (instants vs dates).
## DONE (00:38Z). Nothing running. Return sent via SubagentHandback.
