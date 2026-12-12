# P-A2 — lane P round 2, STEP 1: the ATTACKER of DESIGN-P-v2 on #738 today (session 18, lead A184)
Agent: P-A2, Opus 5.5 (every agent Opus 5.5; Fable spent until 2026-12-17 05:00Z). Started 2026-12-12T14:59:14Z.
T = $B/wt/P (detached ba09ff5, read-only). Scratch $B/scratch/P-A2/. Document $B/lanep/ATTACK-P2.md.
No predecessor notes existed (fresh start).

## Read whole (done)
_COMMON-S18/S17/S16, STAGE-RULES, LEAD-RULINGS A181/A182/A183/A184, lanes/P2.md, DESIGN-P-v2, ATTACK-P, DESIGN-P (v1),
T's ADR-0565/0566/0568, T's printguard.js.

## Progress
- (time not from date -u; before 15:12Z) STEP 6 harness built: $B/lanep/dlg2/{cdp.py,dialog.py,reader.py,run_red.py,redpage/fixed.html}.
  PROVEN RED (hand-made static page, 2 position:fixed bars, Letter, the dialog's own selects):
  `xvfb-run -a -s "-screen 0 1500x1000x24" python -u run_red.py $B/scratch/P-A2/red1 0 1400` ->
  scroll 0 None: 13 sheets, bottom text [1 x13], blue bands [1 x13] (control whole);
  scroll 1400 None: 13 sheets, bottom_text [0 x13], blue_bands [0 x13], sheets_no_bottom 1..13  (RED: the harness SEES it);
  scroll 1400 Default (hf on): 14 sheets, bottom lost on 1..14 too (ADR-0568 said Default not affected on /analysis: on
  this page it IS — new data point). Ticket read back each run (margins 1/0, media Letter).
- (before 15:12Z) IMPORT TRAP proved: `cd T && PYTHONPATH=T/src:T/tests python -c "import schedule_forensics as s; print(s.__file__)"`
  -> /tmp/claude-0/s/670510468272/scratchpad/build/wt/P/src/schedule_forensics/__init__.py
- STEP 1 re-anchor: `git -C T diff c664873d HEAD --stat -- <the 9 paths>` -> README 6, server.py 60, lodestar_shell.py 2,
  lodestar_studio.py 123, printguard.js 55 (5 files, +224/-22). UNCHANGED: lodestar_studio.css, lodestar_studio.js,
  lodestar_launch.py, build_lodestar.py. No hunk touches print CSS/JS of LODESTAR, STATIC_ASSETS' dict, or MODULES.
  Moved anchors: STATIC_ASSETS :201 -> :209 (comment :203-208, "none of Polaris²'s" still there); studio sentence
  :1949-1950 -> :2061-2062; README :105-106 -> :106-107; lodestar_shell.py `title=` of #lsMarking changed (lane X).
  Same line: _HEAD :61-66, mark_bar :94-101, frame :271-300 (`{overlays()}</div>{data}{tail}`), launch import :27-35,
  launch head :157-164 (lodestar_view.js :161, {boot} :162, lodestar_launch.js :163), launch .ls-root :167-218, css
  :497-528 (.ls-print-page :523, comment :518-519, zone :511, root :507, visibility :509), js printPages :740-767,
  listeners :768-769, palette label :798, pins: launch :66/:141/:154, server _STUDIO_SCRIPTS :477-481, pyz MEMBERS
  :514/:590/:638, deck H_CENSUS :40-43, progress_page :1661/:1696/:1732, hygiene :202-203, _Paper :128 (was :126).
- printguard.js on T = 88 lines, 3 IIFEs: brand guard (>=131), scroll save/restore (WINDOW scroll only), selection clear.
- N2 grep: Fullscreen API in STATIC_ASSETS scripts/css: 0 hits (fullscreen:0 in all 7 lodestar_* assets) -> MOOT.
  LODESTAR's "full screen" is its own overlay #lsFull (hidden attr), not the Fullscreen API.
- N3 grep: no CSS-zoom control in LODESTAR (only a comment word "zoom" in lodestar_studio.css:361).
- N6 grep: no lodestar_* asset or LODESTAR python module names base.css / app.css / printguard (0 hits).
- N1 PREMISE PROBE (probe_scroll.py, full Chromium headed, T): LODESTAR's DOCUMENT NEVER SCROLLS: studio example/k3/empty
  doc [1440,900] = viewport, window.scrollTo(0,1400) -> scrollY 0; launch [720 innerH, 720 scrollH] -> scrollY 0.
  The scroll lives in `.ls-main` (overflow:auto): example max 218, k3 max 337 at 1440x900. So printguard's WINDOW
  scroll-to-0 is a NO-OP on LODESTAR; the question is whether an INNER-scroller offset clips.
- First LODESTAR dialog runs on T (run_ls.py): k1 Letter None main 0 -> 1 sheet, mk [2], bands [9,9], src [1];
  k3 Letter None main bottom (337) -> 3 sheets, mk [2,2,2], bands [[9,9]x3], src [1,1,1]: WHOLE. mpp: upload door timed
  out at 180 s in the first try (being probed).
- 15:13Z PROTOTYPE (step 5): copy $B/scratch/P-A2/proto (cp -r T, .git file removed), v2 §4 re-created from its
  WORDS by $B/scratch/P-A2/make_proto_v2b.py (4.1 100vh sheet; 4.3 guard CSS/markup/constants/print_guard()/server
  STATIC_ASSETS/heads; 4.4 the three sentences). Archive rebuilt in the copy: "wrote lodestar/LODESTAR.pyz (1,960,368
  bytes, 60 members)"; node --check OK. Patch $B/lanep/P-v2-on-ba09ff5.patch (7 files; `git -C T apply --check` OK;
  the pyz NOT in the patch — rebuild after applying). README limits line (v2 4.4 "plus a limits line") NOT prototyped (P3 docs).
- 15:12Z N1 battery on T launched: chain.sh T n1/T-out n1/T-n1-{0..3}.json (48 runs: example/mpp1/k3/mpp x Letter/A4 x
  None m0/m300/mbottom + Minimum/Default mbottom + short viewport + rail bottom). mpp = the twin through #lsFile, fields
  form Text9 lanes + Flag9 "Handoff" -> K=2 (163 activities, 2 slides); mpp1 = Flag7 -> K=1 (67 activities).
- 15:14Z STEP 2 RED on T (headless shell, page.pdf, beforeprint dispatched, the REPO's _Paper reader):
  pdfmatrix.py deck -> k3 (K=3, 130-row list) and mpp (K=2, the twin through #lsFile): Letter/A4 100 OK; A5, Executive,
  B5, Statement 100, Letter 120/130, A4 110 -> BAD (k3: 7 sheets, mk [1,0,2,0,2,0,1]; mpp: 5 sheets, mk [1,0,2,0,1]);
  Letter 106/110, A4 103 -> BAD (k3 6 sheets mk [1x6], src alternating; mpp 4 sheets [1,1,1,1]) ; A6 100/200 BAD.
  K=1 example: OK on all but A6 200 % (mk [0], strips [2], src [1]: the strip's text not read whole — the named bound).
  So v2's P3 "a SCHEDULE's deck UNVERIFIED" is now MEASURED red today on a schedule deck (log scratch/P-A2/pm-T-deck.log).
  pdfmatrix.py guard -> /launch, empty /onepager, empty /onepager-compare: 1 sheet, mk [0], strips [0], lines [0]
  (Letter and A4): ONE UNMARKED SHEET (red). Non-Chromium simulation (delete Navigator.prototype.userAgentData): k3
  prints 3 sheets, notice [0,0,0] (no guard: red); example 1 sheet no notice; launch/empty 1 blank sheet.
- 15:19Z P5 re-run (node, $B/scratch/P-A2/node/pg_brands.js on the PROTO archive's printguard.js; archive member
  sha256 bb0f76e8… == src): "lists 12 mismatches 0"; mutant ">= 0": "lists 12 mismatches 1" (Chromium 130 lifts). SURVIVED.
- STEP 2 / E-02-F1 RED: no LODESTAR test reads a printed strip's TEXT+INK from the paper (grep: tests/lodestar read DOM
  computed styles; _pdf_pages counts /Type /Page only). Mutant m-e02 (copy of T; print-color-adjust removed from
  .ls-print-zone .ls-print-mark AND .ls-print-page .ls-print-mark): the strips print at 2.3:1 on white paper (_Paper,
  page.pdf print_background False; T: 10.37:1 at 8.25 pt on #502b85) — and the existing print tests PASS on it:
  deck_browser+studio_browser -k "print_gives or print_is_the_slide_alone or frame_left_in_the_print or credit_left"
  "6 passed"; progress_page -k "each_printed_sheet or sheet_without_its_source or source_line_longer or law_1_a_file"
  "9 passed". The hole is real (red witness owed).
- Proto page.pdf: deck matrix (pm-P-deck.log) k3/mpp/example: every paper and scale OK (sheets == K, mk 2, strips 2,
  src 1) except A6 200 % "mk [0]": the strip's text WRAPS to two lines there ("CONTROLLED UNCLASSIFIED" / "INFORMATION •
  CUI", both on the sheet, _Paper lines y 49.5/66.0 and 241.5/258.0; looked at: a6ex-1.png) — the marking is whole,
  the one-line reader misses it. A witness must join a strip's wrapped lines or name A6 200 % as the bound. (T: same
  wrap on K=1.) Proto guard (pm-P-guard.log): lifted launch/empty/empty-compare -> 1 sheet, mk 2, strips 2, empty 1,
  inks marks 10.37:1 @8.25 pt, sentence 18.48:1 @12 pt; non-Chromium k3/example/launch/empty -> 1 sheet, mk 2, notice 1,
  src 0, lines 3 (nothing else), notice 18.48:1. Proto ink (bg off/on): 10.37:1 every strip.
- 15:24Z §7 PIN CENSUS, non-browser, on the proto (census.sh, one file per pytest; every tests/lodestar non-browser
  module but progress_page / schedule_page): total 1418 passed, 9 failed = EXACTLY v2 §7's 9 (deck_studio NEW_FINE 1;
  launch :141/:154 + _LAUNCH_ASSETS 2; pyz 59-members + crlf 2; server _STUDIO_SCRIPTS x4). test_lodestar_py310.py
  "11 passed"; page_hygiene "13 passed" (colour census holds: tokens). The same 9 on T (+ launch's other 3): "12 passed".
- N1 BATTERY ON T DONE (n1/T-n1-*.log, summ.py): 48 of 48 runs WHOLE — example/mpp1 (K=1, the fixed zone) and k3/mpp
  (K=3 / K=2 decks) at Letter and A4, None (main scroll 0 / 218-300 / bottom 218-464), Minimum and Default (bottom), a
  short viewport (main 618-864), the rail at its bottom (1807-2505): every sheet mk 2, two bands of equal height
  (9 px @40 dpi), src 1; after the print the inner scroll is unchanged; window scroll 0 throughout.
- N1 premise (probe_scroll2.py, headless): studio k3 at 1440x900 / 800x400 / 360x640 / 1440x300 and compare 1440x900:
  scrollWidth/Height == viewport; window.scrollTo(5000,5000) and scrollIntoView() on EVERY element -> scrollX/Y 0, 0.
  LODESTAR's document cannot scroll (.ls-root height:100vh overflow:hidden; html,body height:100%).
- Positive control queued (T-pos / P-pos): a served-CSS MUTANT that lets the document scroll (min-height 300vh), printed
  at window scroll 0 / 1400 — does LODESTAR's fixed K=1 zone clip like ADR-0568's bars? and does the proto's printguard
  scroll it back first?
- 15:30Z STEP 2 through the REAL dialog on T (n1/T-red.log): /launch Letter Default -> 1 sheet mk [0] bands 0;
  empty /onepager Letter None -> 1 sheet mk [0]; NON-CHROMIUM sim k3 Letter Default -> 3 sheets, notice [0,0,0] (no
  guard); k3 A5 None -> 7 sheets mk [1,0,1,0,1,0,1]; mpp (the twin, K=2) A5 None -> 5 sheets mk [1,0,1,0,1]; mpp Letter
  130 None -> 5 sheets mk [1,0,1,0,1]. All RED as the brief predicts.
- N3 on T (n1/T-zs.log): browser zoom by 4 real Ctrl+= presses -> devicePixelRatio 1.75, inner 823x514; example and k3
  at Letter None and Default: 1 / 3 sheets, mk 2 each, src 1 — the same as at 100 % (the K=1 zone and the deck sheets
  are sized by the page area, not the window).
- N4 on T: text selected (#lsTakeaway) + a REAL Ctrl+P -> the dialog OFFERS "Selection only" (ticket selectionOnly
  true): example and k3 at Letter Default -> ONE sheet, mk [0], bands 0: BLANK but for Chrome's own header/footer
  ("12/12/26, 3:25 PM  Timeline — LODESTAR", "127.0.0.1:35251/onepager  1/1") — an UNMARKED sheet, no schedule
  content (the selection is in a visibility:hidden-in-print area). Through window.print() the box is not offered
  (ticket false) and the page prints marked. Slide text cannot be selected (.lss{user-select:none}; a Range over
  "#lsSlide svg text" -> "" ; n1/T-sel3.log), so no print-visible text can be the selection: the unmarked sheet is
  blank. Same CLASS as the launch/empty unmarked sheet (no content, no marking).
- N5 (probe_order.py, headless): on the proto every page's listeners in registration order:
  [beforeprint printguard.js (scroll), afterprint printguard.js (scroll back), beforeprint printguard.js (selection),
  beforeprint lodestar_studio.js (printPages), afterprint lodestar_studio.js (noPrintPages)] — printguard first, as the
  design needs; launch: printguard's three only. CSP violations [] and console errors [] on T and proto;
  /static/printguard.js 404 on T, 200 (4003 bytes) on the proto; lifted True on the proto (Chromium 158 headless shell).
- PROTO GUARD through the REAL dialog (n1/P-guard.log, 17 runs, 0 flakes): NON-CHROMIUM sim -> k3, example, compare,
  empty studio, launch at Letter None AND Default: 1 sheet, mk [2], src [0], notice [1] each; after the in-page switch
  (flip) -> 1 sheet umk [2], mk [0], notice [1]; LIFTED nothing-to-print (empty studio, launch, empty compare, Letter
  None) -> 1 sheet mk [2], empty [1], notice [0]; SCRIPTING OFF + real Ctrl+P (k3 studio, launch; Default) -> 1 sheet
  mk [2], notice [1]; LIFTED k3 after the flip, A5 None -> 3 sheets umk [2,2,2], src [1,1,1].
- 15:31Z H_CENSUS on the proto: 594 -> 599, 878 -> 883, ids (92, 99) and their sha unchanged, slide 143/194
  (assert printed) — v2 §7 10-11 reproduced.
- WITNESS 4 OF v2 FELL AS WORDED (w4.py, page.pdf + _Paper, T vs proto): Letter / A4 100 % deck sheets: the TEXT of
  every sheet equal and in order, sheet counts equal (K), BUT every line's y moves (max dy 28.5 pt Letter, 12.0 pt A4)
  and every fill moves: the bottom strip's baseline 549.0 (T) -> 577.5 (proto) on Letter, 549.0 -> 561.0 on A4 — the
  sheet is now the page area (7.7 in on Letter at .4in margins) not 7.3 in. The K=1 zone: identical (dy 0; 577.5 / 561.0
  on both) — the deck now matches the one-slide print. "Every recovered part equal" cannot be the witness; "the same
  words on the same sheets, K sheets" can.
- WITNESS 2 (w2.py, page.pdf + _Paper, k3, A5 100 and Letter 130): T BAD in all 10 (7 sheets); proto OK in all 10 —
  dark/bright/contrast/console CUI and dark after the in-page switch to Unclassified (umk [2,2,2], mk 0).
- 15:35Z WITNESS 11 on the proto through the REAL dialog (n1/P-w11.log): k3 (K=3) and mpp (K=2, the twin) at A5 None,
  A5 Minimum, Letter 130 None, A4 110 Default, Legal None, Letter 106 Default, A4 103 None -> 14 of 14: sheets == K, mk 2,
  two equal bands, src 1. The button route (#lsPrint) timed out in the DRIVER (page.click waits while window.print()
  blocks the page) — driver fixed (click from a setTimeout), re-queued as P-btn.
- N3 on the proto: zoom 175 % example/k3 Letter None/Default: 1 / 3 sheets marked, src 1 (as T).
- N4 on the proto: the same selection + real Ctrl+P: ticket selectionOnly FALSE (the selection cleared on beforeprint:
  the box is not offered), the whole page printed marked: example 1 sheet mk 2 src 1; k3 3 sheets mk 2 src 1; after
  the print getSelection() length 0 (not given back — printguard's stated behaviour). T: the same Ctrl+P prints the
  blank UNMARKED sheet (above).
- 15:41Z §7 BROWSER CENSUS on the proto (census-P-br.log, one file per run): deck_browser 2 failed / 11 passed
  (the two H_CENSUS cases), launch_browser 14, page_hygiene_browser 9, frame_browser 49, progress_page 83, studio_browser
  80, page_space_browser 76, schedule_page_browser 162, schedule_card_browser 13, glyph_table_browser 19,
  progress_browser 45, schedule_page 539 -> 1097 passed, 2 failed. Non-browser 1418 / 9. TOTAL: 11 pins move = v2 §7's
  eleven, BY NAME, no other. (POLARIS's print modules NOT run: no POLARIS file changes in the proto — diff -rq lists 6
  LODESTAR files; printguard.js unchanged.)
- v2 §5 bound, re-created with a list (a 300-char file name; LODESTAR caps the source line at 175 chars), page.pdf:
  T A6 200: 14 sheets; proto A6 200 / A6 150 / A5 200 / Statement 200: 3 sheets each, the bottom strip whole (wrapped
  to two lines at A6, both on the sheet: pdftotext). A's 330-char COMPARE case: NOT RE-RUN (no Compare state built).
- 15:45Z PROTO N1 (P-n1-*.log): 24 of 24 WHOLE (example/mpp1/k3/mpp; Letter/A4; None m0/mbottom, Minimum,
  Default, short viewport); inner scroll unchanged after the print; lifted True. Button route re-run (P-btn.log): k3 A5
  None 3 sheets 2+2+1; example Letter 130 None 1 sheet 2+2+1.
- POSITIVE CONTROL (served-CSS mutants, in memory): the document made to scroll (html,body height auto; .ls-root
  min-height 300vh), window scrolled 1400 px (win_at 1400) -> T: example 1 sheet and k3 3 sheets WHOLE at None AND
  Default (T-pos.log, 8 runs); proto the same 8 WHOLE and the window given back to 1400 after the print (P-pos.log:
  "win": 1400 after). And with .ls-root's print rule (:507, position:fixed) also removed (T-pos2.log): example K=1 prints
  3 sheets, the slide REPEATED on each (each 2 + 2 + 1), whole at w0 / w1400, None / Default — no clip; the duplicate
  is the defect :507 exists to stop (its twin test_mutation_a_frame_left_in_the_print_flow_prints_two_sheets exists).
  So ADR-0568's scroll clip did NOT appear on any LODESTAR print shape measured, even with the document forced to
  scroll; the harness that reads these runs SEES that clip on fixed.html (red proof above). N1: no LODESTAR defect.
- N6 census (census_assets.py, every request on launch / empty studio / k3 / compare + beforeprint): T requests 16
  static files, proto 17 (+ static/printguard.js); base.css / app.css requested: [] on both. CONFIRMED.
- Batteries and helper scripts copied to $B/lanep/dlg2/batteries/ (survive if the lead commits dlg2).
- 15:47Z N4 ON MAIN (ad6bfeb, `git archive origin/main src tests tools/lodestar pyproject.toml` into
  scratch/P-A2/main; LODESTAR VERSION "2.4.0"; import trap: schedule_forensics from main/src): the same selection +
  real Ctrl+P -> selectionOnly true -> 1 sheet, mk [0], bands 0, only Chrome's header/footer text; /launch Letter
  Default -> 1 sheet mk [0]. So main's LODESTAR prints the same blank UNMARKED sheets (no schedule content). Same class
  v2/R-100 already scoped into lane P (the launch page's unmarked sheet), not a new content leak.
- 15:48Z DONE. ATTACK-P2.md complete (sections 0-9); RETURN written. lead_ruling_needed set for N4 on main
  (the brief's stop condition), with the recommendation "no main hotfix". Scratch left under $B/scratch/P-A2/ (proto,
  m-e02, main copies, PDFs, logs) — gone with the container unless committed; the numbers are here.
