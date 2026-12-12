# Pe-atk notes (A178) start Tue Dec  8 16:38:41 UTC 2026
Tree: scratch/Pe-atk/t = git archive d5935f66 (import printed: .../Pe-atk/t/src/schedule_forensics/__init__.py). Main tree HEAD d5935f66 printed.
Probes scratch/Pe-atk/probes, outputs scratch/Pe-atk/out. One process at a time.
- a1 (one clock, both programs on the real date): timeline-006 K2 / compare-068 K3 pages equal BYTE FOR BYTE: True/True; POLARIS² pdf 404;
  xlsx names equal (11/16), one sheet differs, equal after name map.  -> E1 VERIFIED under one clock (LodestarServer(0, ls) = real clock).
- a2 (E9): twin_xlsx(case.rows) upload -> 303 but pages None (NO deck) for all 4 cases. pop.workbook(case.rows) -> pages equal for
  timeline-006/-005/compare-068; compare-014 (3 risks) NOT equal (25/27/28 vs 29/28/26) -> E9 FALLS as written.
- a3: LANE_PALETTE 10, LANE_COLORS 10; 117 K>=2 decks, 2709 lanes: color != index%10: 0 -> MA3 (edge from lane.index) EQUIVALENT.
  place-hue != colour-hue: 1361 -> a PLACE mutant has teeth.
- b1 (chromium, F-2 at d5935f66): LODESTAR studio pager timeline-006 p1 20 lanes (10 idx>=10) band!=chip 0, p2 18 (18) 0; compare-014
  p1-3 idx>=10 6/15/14, 0 differ; POLARIS² every page 0 differ. pageerrors []. -> F-2 is NOT a defect at d5935f66 (fixed by D2p,
  lodestar_slide.js laneHue reads ln.color; POLARIS² onepager*.js laneVar(ln.color) both band and chip).
- b2 (E7, timeline-005 POLARIS²): slide print: poppler [2,2], strip-fill found [2,2]; window-holds-nothing: poppler Letter
  [1,0,0,0,0,1], A4 [1,0,0,0,1]; strip fill found [0,0,0,0,0,0] / [0,0,0,0,0] -> the fill instrument is 0 even on the MARKED sheets
  1 and n (the page banner's background does not print): it cannot see R-56 either way. E7 FALLS.
  (my first b2 run used emulate_media("screen") -> page.pdf printed SCREEN media: [1,1] / 7 sheets — discarded, instrument error noted)
- b3 (MC4: .cui-banner{position:fixed} added): poppler Letter [0,0,0,0,0,2], A4 [0,0,0,0,1]; fill [0..0] -> MC4 does NOT flip XPASS
  (it makes the marking worse). E7's "position:fixed prints on every sheet" FALSE in this Chromium.
- a4: timeline-006/compare-068/compare-014 later pages carry NO hue page 1 lacks (POLARIS² colour%10, LODESTAR PAL); timeline-005
  page 2 adds POLARIS² 5-9 / LODESTAR hue-index 5; 55 decks have such a page.
- a5 (E4) VERIFIED: index>=10 decks timeline [42 all, 34 K>=2], compare [46, 44]; timeline-006 K2 max 37, compare-014 K3 max 44.
- Shared actions: app.py and server.py export routes call the SAME onepager_actions functions (app.py 4378/4466, server.py 935-962);
  POLARIS² passes (data date, marking, "POLARIS²", clock). So A1's cross-program equality sees only the route wrapper.
- LODESTAR marking = web.lodestar_shell.marking(ls.unclassified), NOT web.chrome._cui_marking (LodestarState has no ai_config).
- LODESTAR population: test_lodestar_page_space_browser paints pop.build (OLD seam) layouts only; NO LODESTAR test paints every page
  of the population's K>=2 decks (Pj's covers POLARIS² 44+64 only, risks excluded) -> a gap the draft does not name.
- No duplicate test basenames exist; a dup-name pair reports/ + web/ collects fine (2 passed) -> survived.
- R-57 (new, 17:15Z): onepager*.js gets a MutationObserver (Pj's OWNS) after d5935f66; CI fonts (Liberation) differ from local (Carlito).
- m1 (Compare pptx top strip off on slides 2..K): deck_exports + painters "3 failed, 127 passed" — only old_bytes[pptx|pdf|xlsx]
  (pristine "3 passed"); no marking test names it -> A2's Compare half is new.
- WROTE notes/ATK-Pe-AMENDMENTS.md (17 amendments + survived list). Next: RETURN. No process alive.
