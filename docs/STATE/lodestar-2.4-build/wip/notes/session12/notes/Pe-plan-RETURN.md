# Pe-plan RETURN (planner of G6 stage Pe; A178; Opus 5.5) — 2026-12-08 ~16:45Z — DRAFTED
BRIEF: /tmp/claude-0/s/140378229121/scratchpad/build/planR/briefs/G6/Pe.md (157 lines, in the shape of G5/Pj.md).
Read whole: PLAN-R, JUDGE-P, planP Pe.md, _COMMON-P, _COMMON-R4, STAGE-E-G5, LEAD-RULINGS-A178 (R-27..R-56), the A177 / A176 lines on
Pe / renders (R-3, R-22, R-24, R-26), Pj-v2-r2 / D2e-v2-r2 RETURNs, G5/Pj.md; the test names + docstrings of the five G5 files and of
deck_exports, deck_studio, deck, deck_layout, onepager_deck_page, progress_browser, restore_api. No file under M edited; no git write.
Probes: scratch/Pe-plan/probes (p1-p6, b1-b2), outputs scratch/Pe-plan/out, tree scratch/Pe-plan/t = git archive d5935f66 (import printed).

OWNS: the three NEW files of PLAN-R's G6 row, split by job: reports = both programs' EXPORTS (no browser); lodestar = the studio over real
HTTP (no browser); web = THE browser module (both programs' screens + sheets). R-52 (3): the launch text only in the browser module.
DEDUPE: the brief lists, by test name, every G2-G5 test that already holds an old-Pe item (K-slide exports, strips + source per slide,
restore of a K deck at function level, the pair's five painters on LODESTAR, per-page paint in the default view / theme, print = K marked
sheets in both programs, F-2 on LODESTAR's painter by a hand layout, headline K, HTTP restore at K = 1) and drops each. Pe keeps: ONE session
across BOTH programs page for page; four views / four themes on EVERY page; F-2 on the exports + through both pagers + by eye; LAW 1 per
page / sheet across both programs (the Excel-list sentinel on LODESTAR's sheets is held nowhere); the studio over HTTP at K >= 2 with
pptx / pdf / xlsx restore; R-56 visible; the look; the gate.

EXECUTED premises (d5935f66):
- p4: LODESTAR /api/state pages vs POLARIS² #opPages, one session: timeline-005 K 2 [58,52], timeline-006-many-lanes K 2 [36,33],
  compare-068 K 3 [35,30,32] — equal but subtitle / subtitle_lines (clock words; my LODESTAR clock = data date). Equal under one frozen
  clock: UNVERIFIED (the builder's first print).
- p6b: the two routes' pptx: same members (21 / 23), equal after the program name -> X, except the JSON spelling "POLARIS²" in slide 1's
  settings (builder adds it). p6 (difflib) timed out, exit 143 — replaced, no effect.
- p5: F-2 on the pptx today: timeline-006 slide 1 20 lanes (10 index >= 10), slide 2 18 (18): edge == chip, 0 differ.
- p3: population decks with index >= 10: timeline 42 (34 K >= 2), compare 46 (44). p2: the real files reach none (F-2's look is synthetic).
- b1 (chromium + local pdftotext): R-56 REPRODUCED — /onepager timeline-005 no slide: Letter 6 [1,0,0,0,0,1], A4 5 [1,0,0,0,1];
  /onepager-compare compare-068 no slide: Letter 17 [1,0x15,1], A4 16; with a slide every sheet [2,..].
- b2: LODESTAR studio, no slide: ONE sheet, 0 words, no strip (no data printed); deck: 2 sheets each marked twice + source.
- p1 (real committed goldens fuse_ltf, clock 2025-06-02 MY choice): LTF2 Event/Handoff 186 K 3 [60,87,39] continued [[],[0],[0]];
  LTF Event/Handoff 185 K 2 [104,81]; 4 extras via build_deck(doc.items) moved nothing — UNVERIFIED path; the look uses the studio forms.
- ci.yml :163-165 fails the browser job on "skipped" only: a strict xfail is legal there. A .cui-banner DOM count cannot see a
  `position:fixed` fix (E7): the R-56 pin needs a per-sheet PDF read without poppler (Pj's `_pdf_paints` + the strip's fill) —
  feasibility UNVERIFIED; the brief makes the builder prove it on slide sheets first, else STOP.
WHAT FELL: the old brief's L1.xml / L2.xml ($B/scratch/P-plan/x/, another session's /tmp) are GONE -> the committed goldens
tests/fixtures/golden/fuse_ltf/Large_Test_File{,2}.mspdi.xml.gz (same aliases Event / Handoff present: grep). "F-2 on the real file": no
real mapping tried reaches lane index 10 -> synthetic timeline-006. A no-slide print "marked by DOM count" -> needs the PDF (E7).
Mutants named (cap 9): MA1-MA3, MB1-MB2, MC1-MC4 (MC4 flips the R-56 xfail to XPASS).
NUMBERS / LAW 1 for stage E: listed in the brief, each with its provenance (probe + tree).
UNVERIFIED: E1 under one clock; E2's last spelling; E7's instrument; E8's extras path; E9 (upload of twin_xlsx(case.rows) == pop.session);
the look itself; CI poppler (taken from R-45).
Memory: the index was read; no note bore on this plan; none used.
