# D2e-brief notes (session 12, lead A178) — drafting the G5 brief D2e at d20f393d BEFORE G4
- 13:34Z tree: scratch/D2e-brief/t (git archive d20f393d); import printed .../scratch/D2e-brief/t/src/schedule_forensics/__init__.py
- soffice /usr/bin/soffice; pdftoppm /usr/local/bin/pdftoppm; pdftotext /usr/bin/pdftotext (which)
- read: _COMMON-R3, A176/A177/A178 rulings, PLAN-R 1-9, G4 Pb/Pq briefs, ATK-Pb/Pq, G4-CRITIC, G3 D2p (format)
- plan9 page line = D2-PLAN (a) row 16 (ruling 15): `_SLACK_WHERE` ends "the slide itself does not draw driving slack yet." -> plan9 D2e brief item 1
- at H: _SLACK_WHERE still ends with that clause (lodestar_studio.py, _slack_section last part)
## probes (scratch/D2e-brief/probes/, run from t with PYTHONPATH=$PWD/src:$PWD/tests)
- p1_line.py: target|runs [] ... page says 'does not draw driving slack yet': True; show|runs ['DS 1.00 d', 'DS 0.00 d', 'DS 0.00 d', 'DS 0.00 d (target)'] legend +'slack' | page says ...: True; change|runs ['DS 1.00 d (was 1.00 d, +0.00 d)', 'DS 0.00 d (was 1.00 d, −1.00 d)', ...] page says: True
- grep pins: schedule_card :42 HELP (== SCHEDULE_HELP unescaped; MOVES if clause added), :61 SLACK_WHERE = first sentence only (:651 `in`; HOLDS if sentence 1 kept), schedule_words :1832 (.mpp, MS Project XML: HOLDS); no other test names _SLACK_WHERE / "draw driving slack yet" (plan9 "no test pins it" FELL in part: schedule_card pins its first sentence)
- p2_pair.py 120: K 3 items/page [41, 41, 39]; page1 runs 41 spans 8 marks 5; p2 41/9/6; p3 39/9/6; legend progress+slack all 3; H studio slide items 115 left_off 6 label_pt 3.4; pptx Done part/slide [8,9,9] Done mark [5,6,6]; pdf % Done part/page [8,9,9] mark [5,6,6] DS runs/page [41,41,39]; libreoffice 1.5 s fonts Carlito; LO poppler 'DS' words/page [42,42,40]; PDF poppler [42,42,40] (+1 = the legend's DS glyph); total 3.4 s. By hand: multiples of 7 in 1..120 = 17 (span+mark), multiples of 11 not of 7 = 9 (span, no mark) -> 26 spans / 17 marks; runs 120 + target = 121
- p3_dom.py (browser 1): H's LSSlide.paint on compare_layout_json(deck.pages[k]): page1 groups 41 spans 8 marks 5 runs 41 labels-with-extras 41 dom_scene problems 0 unplaced []; p2 41/9/6/41/41/0; p3 39/9/6/39/39/0; 0.8 s
- p4_digests.py: d2b 33 schedule 31 deck23 49 -> 113 cases; _SLACK_WHERE in studio_state regions: 21 (all compare schedule pairs); SCHEDULE_HELP in regions: 0 (only empty/_waiting pages); 66.8 s
- p7_k.py: of the 21: K 30 c3-ssi-compare-window, K 3 schedule-compare-120-tasks, K 7 schedule-compare-300-tasks; K=1: 18 (s3 x5 compare, s4 x3 compare, s8 compare, c1, c2 x7, schedule-compare-30-tasks)
- p5_restore.py: live (runs, spans, marks)/page [(41,8,5),(41,9,6),(39,9,6)]; restored from pptx K 3 same, slack (999, True, True), page-1 json equal True; from pdf: same
- p6_print.py (browser 2): H print Letter sheets 1, 'DS' words [116], marking strips letter-spaced ("C O N T R O L L E D ...": a plain count reads 0 — fold spaces), file names only in the subtitle (no source line: R-32); A4 same; pageerrors []
- painters_render at H: 3 picked tests "3 passed in 4.11s"; 46 collected
- words: _STEM hits [] for old/new _SLACK_WHERE and new HELP (default words below)
- p8_polaris.py: load_compare -> None | slot None | msg 'Could not read that file: not a valid .xlsx file (bad zip)' error True
- DONE ~14:10Z: brief written planR/briefs/G5/D2e.md (22525 B, 18 AFTER-G4 marks); RETURN in notes/D2e-brief-RETURN.md
