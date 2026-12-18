# P-F2 — lane P round 2, STEP 2: the FOLDER (DESIGN-P-v3), session 18, lead A184
Agent: P-F2, Opus 5.5 (every agent Opus 5.5; Fable spent until 2026-12-17 05:00Z). Started 2026-12-12T16:22:23Z (date -u).
T = $B/wt/P (detached ba09ff5, read-only). Scratch $B/scratch/P-F2/. Outputs: $B/lanep/DESIGN-P-v3.md, $B/lanep/P-v3.patch.
No predecessor notes existed (fresh start).

## Read whole (done, before 2026-12-12T16:22:23Z)
_COMMON-S18/S17/S16, STAGE-RULES, LEAD-RULINGS A181/A182/A183/A184 (R-168 rules N4: no main hotfix; lane P closes it;
verifier case Ctrl+A + Selection only, K=1 and K=3, T and build, paper read), lanes/P2.md, DESIGN-P-v2, DESIGN-P (v1),
ATTACK-P, ATTACK-P2, P-A2.md, P-A2-RETURN.md, P-v2-on-ba09ff5.patch, T's ADR-0565/0566/0568, T's printguard.js (88 lines),
the harness dlg2/{run_ls,lsrun,dialog,cdp(head),summ}.py.

## Import trap
`cd T && PYTHONPATH=T/src:T/tests python -c "import schedule_forensics as s; print(s.__file__)"` ->
/tmp/claude-0/s/670510468272/scratchpad/build/wt/P/src/schedule_forensics/__init__.py . T: `git status --porcelain` 0 lines; HEAD ba09ff5e.

## Progress (times from date -u)
- 16:25:30Z PROTO: `cp -r T $S/proto` (.git file removed; a scratch git base commit for the diff), `git apply $B/lanep/P-v2-on-ba09ff5.patch`
  (check clean; 7 files +72/-8), archive rebuilt in the copy: "wrote lodestar/LODESTAR.pyz (1,960,368 bytes, 60 members)" (== P-A2's).
- 16:25:30Z HARNESS RED FIRST (re-run, `cd dlg2 && xvfb-run … python -u run_red.py $S/red 0 1400`, log $S/dlg3/red.log):
  scroll 0 None 13 sheets sheets_no_bottom []; scroll 0 Default 14 []; scroll 1400 None 13 sheets bottom_text [0 x13]
  sheets_no_bottom [1..13]; scroll 1400 Default 14 sheets_no_bottom [1..14]. The harness SEES the clip (P-A2's line reproduced).
- Own drivers (copies, not edits of P-A2's): $S/dlg3/run_ls3.py (run_ls.py + "ctrla" real XTEST Ctrl+A, "inputsel", pdftotext text per
  sheet), $S/dlg3/pdfm3.py (pdfmatrix.py + in-memory MUTANTS, the N4 EVENT witness, a JOINED strip reader). Ctrl+A battery running.
- 16:27:09Z R-168's VERIFIER CASE, run now by the folder (real dialog, a REAL Ctrl+A then a REAL Ctrl+P through XTEST, the
  dialog's "Selection only" box ticked when offered; $S/dlg3/sel-T.json / sel-P.json; logs sel-T.log / sel-P.log; PDFs out-*-sel/):
  T (no guard): example K=1 Letter Default: selection 4297 chars, ticket selectionOnly TRUE -> 1 sheet, mk 2, 90 words =
    Chrome's header/footer + the two strips + "Source: example-list.xlsx · 6 items · generated 2026-09-30 by LODESTAR" — the
    slide itself NOT printed (its text is unselectable; looked at: look-T-ca-k3-1.png, strips + source line on a blank sheet);
    k3 K=3 Letter Default: 3 sheets mk [2,2,2], 90 words each; k3 Letter None: 3 sheets mk [2,2,2] (strips + source only).
    => the lead's reading in R-168 SURVIVES its refutation attempt: a select-all reaches the strips, so the paper is MARKED;
       no slide text, no unmarked sheet. (Selection only != the slide: the analyst gets strips and a source line, no slide.)
    #lsTitle input text selected (12 chars) + Ctrl+P: ticket TRUE -> 1 sheet mk 0, 8 words (Chrome's header/footer only):
       a BLANK UNMARKED sheet — N4's class through a TEXT BOX (new shape, content-free: the input is hidden in print).
    scripting OFF + Ctrl+A (example; k3): ticket TRUE -> 1 sheet mk 0, 8 words: BLANK UNMARKED (N4's class, scripting off).
  PROTO (v2 = served printguard.js): Ctrl+A example: ticket FALSE (box not offered) -> 1 sheet mk 2, 170 words (the slide),
    selection after the print 0; k3 Default and None: 3 sheets mk [2,2,2], ~300 words each (the whole deck; looked at:
    look-P-ca-k3-1.png); #lsTitle selected: ticket FALSE -> 1 sheet mk 2, 170 words — BUT the input's selection is still there
    after the print ("sel": 12): the box was not offered although the text-box selection survived (mechanism NOT measured).
- 16:30:03Z PARTIAL selections (sel2-*.json/log; a REAL triple-click on the rail's first .ls-fine sentence, then a REAL Ctrl+P,
  "Selection only" ticked when offered): T scripted: 228 chars selected, ticket TRUE -> 1 sheet mk 0, 8 words (BLANK, UNMARKED);
  PROTO scripted: 333 chars, ticket FALSE -> 1 sheet mk 2, 170 words (the slide, marked), selection 0 after;
  T scripting OFF: ticket TRUE -> 1 sheet mk 0, 8 words (blank unmarked); PROTO scripting OFF: ticket TRUE -> 1 sheet mk 0,
  8 words — BLANK, UNMARKED: the hole printguard.js cannot close (no script runs) — ADR-0568's "scripting off + Selection
  only" limit, UNVERIFIED for POLARIS, now MEASURED for LODESTAR's build. Content-free: with scripting off every print-visible
  node but the guard is display:none in print, and the guard is display:none on screen (only Ctrl+A reaches it -> then the
  guard sheet prints MARKED, measured above: P-nojs-ca-* mk 2 + the notice).
- 16:3xZ N4 CI-SHAPED EVENT WITNESS (pdfm3.py event; headless shell; a Playwright Control+A, then ONE evaluate: selection
  length, window.scrollTo(0,1400), dispatch beforeprint, selection length again; then #lsTitle filled + select(), the same):
  T: example 4297 -> inside 4297 (ranges 1); k3 4408 -> 4408; /launch 2197 -> 2197; compare 11392 -> 11392; #lsTitle [0,19] -> [0,19]
  (RED: nothing clears it). PROTO: 4402 -> 0 (ranges 0); 4513 -> 0; 2197 -> 0; 11497 -> 0; #lsTitle [0,19,19] -> [0,0,0] (GREEN).
  Window scroll on every page T and proto: scrollTo(0,1400) -> [0,0] (the document cannot scroll: printguard's scroll block is a
  no-op for LODESTAR — P-A2's N1 premise re-run, SURVIVED). Logs pm-T-event.log / pm-P-event.log.
- E-04-F1 matrix re-run (pdfm3.py deck = P-A2's pdfmatrix + a JOINED reader; k3 K=3, mpp = the twin through #lsFile Text9/Flag9
  K=2, example K=1; 14 paper/scale cases each): T: k3 BAD on A5/Executive/B5/Statement/Letter 120/130/A4 110 (7 sheets
  mk [1,0,2,0,2,0,1]), Letter 106/110 + A4 103 (6 sheets mk [1]*6), A6 100 (8), A6 200 (14, mk all 0); mpp BAD 5 sheets
  [1,0,2,0,1] and 4 sheets [1,1,1,1] the same way; example OK everywhere but A6 200 one-line mk [0] (joined OK).
  PROTO: every case sheets == K, mk 2, src 1, EXCEPT A6 200 % one-line mk 0 (k3 [0,0,0], mpp [0,0], example [0]) where the
  JOINED reader reads ["CUI","CUI"] on every sheet -> verdict_joined OK on 42 of 42. P-A2's lines REPRODUCED.
  a6 set (proto): the one-line reader also reads 0 at A6 150 % and A5 200 % (the strip wraps there too); joined: CUI,CUI on all.
- GUARD (pdfm3 guard, Letter): T: /launch, empty /onepager, empty compare -> 1 sheet mk 0 strips 0 lines 0 (UNMARKED); simulated
  non-Chromium k3 -> 3 sheets, no notice (no guard); after the flip umk [2,2,2] inks 5.48. PROTO: lifted nothing-to-print ->
  1 sheet mk 2, empty 1, lines 3, inks 10.37 + sentence 18.48; non-Chromium k3 / example / launch / empty -> 1 sheet mk 2,
  notice 1, src 0, lines 3, notice ink 18.48; after the in-page flip umk 2, mk 0 (bars follow data-ls-mark).
  INK (proto, bg off/on): every strip 10.37:1.
- 16:32:28Z MUTANTS on the proto, the CI-shaped route (pdfm3.py, each served in memory by lsrun's patch; anchor asserted present;
  logs $S/dlg3/pmm-<name>.log), each RED on the witness that names it:
  m7in (.ls-print-page height 100vh -> 7.3in): k3 A5/Executive/B5/Statement/Letter 120/130/A4 110 -> 6 sheets mk [1,0,1,0,1,0] BAD;
  mPG (printguard never adds the class): k3 every paper lifted False, 1 sheet, src 0 (the guard sheet, not the deck) BAD;
  mInk (print-color-adjust off the deck's strips): k3 Letter bg off min ink 2.3:1 (bg on 10.37) BAD; example (K=1 zone) 10.37
    (the zone has its own rule: the mutant does not reach it — a twin for the zone is a separate mutant);
  mHide (the three hide rules emptied): non-Chromium k3 -> 4 sheets (guard + 3 slides), example -> mk 3 + src 1 on one sheet;
  mVis (the guard's descendants not forced visible): every guarded sheet mk 0 strips 0 notice 0 (blank);
  mEmpty (the :has nothing-to-print rules off): lifted /launch, empty studio, empty compare -> mk 0 (unmarked) BAD;
  mMark (python seam: the guard's bars without data-ls-mark): non-Chromium k3 after the in-page flip -> mk 2 umk 0 (STALE CUI);
  mGuardInk (print-color-adjust off the guard's bars): strips 0, ink 2.3:1 on every guarded / nothing-to-print sheet;
  mSel (printguard's removeAllRanges gone) and mSelAsync (deferred by setTimeout 0): event witness inside == before on all four
    pages (4402/4513/2197/11497) and #lsTitle [0,19,19] kept. EVERY mutant RED.
- 16:32:28Z scripting OFF + a selection INSIDE #lsTitle (click, XTEST Ctrl+A in the box, Ctrl+P; sel3-P.json): PROTO ticket
  selectionOnly TRUE -> 1 sheet mk 0, 8 words (BLANK UNMARKED). So user-select:none (scripting:none) could NOT close the
  scripting-off hole (a text box's selection is not stopped by it) — candidate NOT built, reason measured.
- 16:36:27Z PINS on the v3 proto (pt.sh, one file per run; logs $S/dlg3/pt-*.log): pyz 36 passed; pyz with v2's static line kept
  and only the count moved (test_lodestar_pyz_v2static.py, a scratch variant, deleted before the patch): 1 failed at
  `assert all("/lodestar" in m or "/fonts/" in m …)` -> v2's census MISSED this assert (hidden behind len==59): pin 8b.
  launch 5 passed; deck_studio 13 passed; hygiene 13 passed; server 197 passed; deck_browser 13 passed; progress_page
  -k "source_line_longer or source_line_cut" 20 passed; py310 (LODESTAR_PYTHON310 set) 11 passed.
  TIGHTENING red first: T + only the tightened progress_page file ($S/Tt): -k source_line_longer "2 failed, 2 passed":
  [deck] and [deck-of-a-pair] "AssertionError: A6 assert 7 == 3" (where 7 = _pdf_pages(... '/onepager-compare', 'A6')).
- 16:36:27Z DESIGN-P-v3.md written ($B/lanep/DESIGN-P-v3.md).
- 16:38:00Z v2's A6 200 % BOUND RE-MEASURED ($S/dlg3/longsrc.py: the test module's own _long_named sessions — two file names at
  SOURCE_NAME_MAX 120 -> a 330-char Compare source (K=3) / 328 (K=1) — page.pdf + _Paper, the JOINED reader; logs longsrc-T/P.log):
  PROTO Compare K=3 A6 200 %: 3 sheets, joined [["CUI","CONTROLLEDUNCLASSIFIED"] x3] (the bottom strip CUT: its second line
  off its band); A6 150 / 100, A5 200, Statement 200, Letter 130: ["CUI","CUI"] on every sheet. Compare K=1 A6 200 %: the same
  cut — ON T TOO (the K=1 zone, untouched by lane P: pre-existing). Timeline (175-char source) everywhere whole.
  T Compare K=3: 16 / 11 / 7 / 9 / 10 / 7 sheets on those cases (E-04-F1). So W2's Compare deck IS measured on the CI route,
  the bound is REAL (v2's words true), and the joined reader SEES a cut strip (its teeth on a real case).
  Reader note: Compare's line starts "Prior:" — pdfm3's "Source:" counter reads 0 there (a probe artifact; the witness must
  count the page's own line).
- 16:38:28Z PATCH $B/lanep/P-v3.patch (14 files, +113/-27, applies to ba09ff5: `git -C T apply --check` clean; the .pyz NOT in it).
  Prototype gate: ruff check clean, ruff format 11 files formatted, mypy src/ "Success: no issues found in 195 source files",
  bandit exit 0, node --check OK. T untouched (`git status --porcelain` 0). Drivers + batteries copied to $B/lanep/dlg2/p-f2/.
- 16:38:28Z DONE. DESIGN-P-v3.md complete (sections 1-11, §10 Q-a … Q-j). RETURN written.
## UNVERIFIED (also DESIGN-P-v3 §9)
Physical printer; Chrome/Edge stable, Firefox, Safari; pointer clicks on the dialog; Executive/B5/Statement/A6 and a Compare
deck through the REAL dialog (CI route only); why a text-box selection still present after the print is not offered;
the stopped page with many folders; Windows fonts; a real window manager; translate (carried).
## Memory candidates for the main session (learned here, by measurement)
- LODESTAR's document never scrolls (the scroll lives in .ls-main/.ls-rail): printguard.js's scroll block is a no-op there.
- Chromium's "Selection only" prints only the SELECTED nodes that are visible in print; with scripting off and a partial
  selection LODESTAR's build still prints one blank unmarked sheet (content-free).
