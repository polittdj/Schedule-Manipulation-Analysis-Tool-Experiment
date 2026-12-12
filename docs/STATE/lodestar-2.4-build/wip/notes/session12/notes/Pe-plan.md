# Pe-plan notes (planner of G6 stage Pe; A178; Opus 5.5) — started 2026-12-08 ~16:20Z
Tree read: main @ d5935f66 (git rev-parse printed). Probe tree: scratch/Pe-plan/t = git archive d5935f66 (import printed under t/src).
READ WHOLE: PLAN-R, JUDGE-P, planP Pe.md, _COMMON-P, _COMMON-R4, STAGE-E-G5, LEAD-RULINGS-A178 (R-27..R-56), A177/A176 (Pe / render lines:
R-3 by-eye items, R-22 POLARIS² painter dropped, R-24 F-2 on a deck page, R-26), Pj-v2-r2 / D2e-v2-r2 RETURNs, G5/Pj.md (shape).
G5 test heads read (names + docstrings): painters_render (21), progress_page (23), onepager_deck_browser (23), lodestar_deck_browser (11),
onepager_page_space_browser (17); also deck_exports, deck_studio, deck, deck_layout, onepager_deck_page, progress_browser, restore_api.
## probes
- p1 real decks (committed goldens fuse_ltf/Large_Test_File{,2}.mspdi.xml.gz; old $B/scratch/P-plan/x/L*.xml are GONE): out/p1.out
- p2 lane fields with >= 11 swimlanes on the real files: NONE (out/p2.out) -> F-2's look needs a population case
- p3 population decks with lane index >= 10: timeline 42 (34 K>=2), compare 46 (44 K>=2); e.g. timeline-006-many-lanes K 2 (out/p3.out)
- b1 (browser, R-56 re-run, out/b1.out): POLARIS² /onepager timeline-005 slide: Letter 2 [2,2], A4 2 [2,2]; NO SLIDE (window 1990-01-01..02):
  Letter 6 [1,0,0,0,0,1], A4 5 [1,0,0,0,1]. /onepager-compare compare-068 slide 3 [2,2,2] both; NO SLIDE Letter 17 [1,0x15,1], A4 16 [1,0x14,1].
  R-56 REPRODUCED (marking counted per sheet by pdftotext, letter-spacing removed).
- b2 (browser, out/b2.out): LODESTAR studio timeline-005: deck Letter/A4 2 sheets, each (marking 2, source True); NO SLIDE: 1 sheet,
  0 words (blank, no marking, no source) — no data printed; LAW 1 letter ("every printed sheet") vs a blank sheet: LEAD question.
- p4 (out/p4.out): LODESTAR /api/state pages vs POLARIS² #opPages, same session: K and items per page EQUAL (005 [58,52]; 006 [36,33];
  compare-068 [35,30,32]); only `subtitle`/`subtitle_lines` differ — the CLOCK words (my LodestarServer clock = the data date; POLARIS²'s
  = the real clock 2026-12-08). UNVERIFIED that the pages are equal byte for byte under ONE frozen clock: Pe's test must freeze both.
- p5 (out/p5.out): F-2 in the pptx of timeline-006 deck: slide 1 20 lanes (10 with index>=10), slide 2 18 (18): Lane edge fill ==
  Legend chip fill on all (0 differ). Exports read `lane.color` everywhere (pptx.py/pdf.py grep).
- p6b (out/p6b.out): the SAME session's pptx via POLARIS²'s route (TestClient) and LODESTAR's (live server, clock = today): 21 / 23
  members, names equal; every member equal after the program's name -> X in its spellings ("POLARIS²", "POLARIS²" in the settings
  JSON, "LODESTAR") EXCEPT slide1.xml whose first remaining difference was "POLARIS\\u00b2" (JSON-escaped inside descr) — the builder
  replaces that spelling too and prints the result (UNVERIFIED fully equal until then). p6.out: difflib timed out (exit 143) — replaced.
- p1 real files at d5935f66 (clock 2025-06-02, MY choice, not the file's status date): LTF Event/Handoff 185 items K 2 [104, 81];
  LTF2 Event/Handoff 186 K 3 [60, 87, 39] label (7.0, 5.0) continued [[],[0],[0]]; LTF2 Event/Critical Path Flag 70 K 2 [35, 35].
  4 extras (CAM, CLIN, CA-WBS, EVT) through build_deck(doc.items) changed NOTHING — UNVERIFIED that extras reached the labels on that
  path (the studio route is the builder's look). JUDGE-P j3's FILL K=3 [75, 87, 24] was another tree and size rule.
- CI: browser job fails on `^SKIPPED|[0-9]+ skipped` (ci.yml :163-165) — "N xfailed" does not match: a strict xfail is legal there.
- a DOM count of `.cui-banner` cannot see a fix by `position:fixed` (the same 2 elements would print on every sheet) -> the R-56 pin
  must read the PDF per sheet; poppler is not on CI's browser job (R-45) -> Pj's `_pdf_paints` stream reader + the strip's fill,
  UNVERIFIED feasibility (the builder proves it on the slide sheets first).
## DEDUPE map: in the brief.
- DONE 16:46Z: brief planR/briefs/G6/Pe.md (157 lines), RETURN notes/Pe-plan-RETURN.md. No run alive.
