# ATK-Pb notes
started Mon Dec  7 13:04:45 UTC 2026
- tree archived from d20f393d into scratch/ATK-Pb/t
- import printed: .../scratch/ATK-Pb/t/src/schedule_forensics/__init__.py
- read: _COMMON-R3, A177 rulings, A176 (head), PLAN-R 1.2/2/3/5/9, Pb.md, Pb-brief RETURN+notes, Pq.md OWNS
- a1.py (mine): cap130 K 3 items [45,45,40] old.left_off 15; H takeaway "... on one slide"; notices left-off 15; compare K 3; links: deck_link_notes 2, H drawn [F,T,F], over deck [F,T,T]; deck_notes = K-slides sentence only
- a2.py census running (background id bduki0o5k) - no other python till it ends
- a2.py (235.6 s) printed: cases 761 {population 648, d2b 33, deck23 49, schedule 31}; K census {'1': 597, '>=2': 164}; K1 DIFF layout 5 (AT_THE_FLOOR), notes 1 (compare-030); link_notes/links/lanes/today_note/scrub equal at K=1. K>=2: deck_lanes != old 42; max K c3 30 (deck_lanes 824), t3-ssi-timeline-window K 29 deck_lanes 816 page1 29 old 39; K>=2 with old.left_off==0 incl timeline-005, -014, -017 ...; schedule-120-3-2 K2, 3-6 K4
- a3: subtitle carries no source ("Prepared … · slide k of 3"); banner: HTML has it, a 2nd studio_state -> banner None, main lacks lsBanner
- a4 (SSI pair, weight test steps): H HTML 1349436, H /api/state 1342432, regions 925260, layout 273592; deck K 15 pages bytes 1233855 -> /api/state w/ pages ~2576327
- a5 browser H cap130: main scrollHeight/clientHeight [1316, 561]; PageDown from body -> main scrollTop 490 (PageDown scrolls the column today)
- a6: timeline-006 H "35 swimlanes ... on one slide", deck "38 ... on 2 slides"; t3-ssi-timeline-window deck "816 swimlanes, 86 milestones and 783 activities on 29 slides" (H 39)
- whole-static-JS guards outside PLAN-R 3: test_terminal_catch_conflations 8 passed (census 27 sites), test_dd_line_ledger 35 passed + 1 env red (docs/ missing)
- lodestar_slide.js clip ids use module-level serial -> unique across K paints (dup-id hazard refuted)
- a7: window-empty/empty -> layout None and deck None (both kinds)
- a8/a8b browser H cap130 with a Pb-like print build (7.3in page box): no build {Letter 1, A4 1}; built once K=3 {3,3}, each page 2 marks shown 1 svg; rebuilt after remove {3,3}; built twice -> containers 6 {6,6}. (trap: emulate_media("screen") forces screen in page.pdf: use None)
- DONE probes; writing RETURN 
- RETURN written Mon Dec  7 13:18:23 UTC 2026; no background run alive
