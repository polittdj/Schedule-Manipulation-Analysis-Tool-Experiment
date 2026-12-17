# P-RV3 notes (lane P loop 3 RE-VERIFIER, Opus 5.5 high, session 19). Scratch: scratch/P-RV3/. Edits nothing tracked. T = wt/PB.
## start
- Read: P-FIX.md whole (STEP 1-3, LOOP 2, LOOP 3), LEAD-RULINGS-A185 (R-175..R-184), P-FIX3.md + P-FIX3-RETURN.md (claims = testimony, QC-2).
## 16:20-16:25Z — (1) the diff since P-FIX2's tree, my OWN baseline
- base = git archive f197e168 + `git apply` P-B.patch (16 files clean) + P-RV1/guard.diff (P-FIX1's module) + P-RV2/loop2.diff (P-FIX2's) ->
  module == P-FIX3's c/ref0 module (cmp), CSS == c/ref0 CSS. T vs base (diff -rq src tests tools lodestar .github .githooks pyproject): ONLY
  P-FIX1's 5 other files (launch.py, test_launch, test_server, README, ci.yml) + lodestar_studio.css + the guard module. T vs c/ref0: ONLY css + module.
- loop3 css diff (scratch/P-RV3/loop3-css.diff) == P-FIX3's loop3-css.diff body; read whole: +3 guard-mode child copies, lifted element +position,
  lifted .ls-guard-empty{display:block} REPLACED by >:not(.ls-guard-notice){display:block!important;position:static!important}; comment.
- loop3 tests diff read whole: +218 / -9; the 9 '-' = 3 docstring/comment lines + 6 POSITIONING comment lines; LAYER gains 2 string lines (old kept
  in a comment). No assert / parametrize list removed or changed. Specificities re-computed by hand: child plain (0,3,2), id (1,3,2), lifted element
  (0,5,2), lifted child (0,6,2) — the comment's numbers are right.
## 16:21-16:24Z — (2) witnesses RED on the pre-fix tree (c/pre = copy of T with base's CSS; LAYER reverted to the old block in the COPY's module only)
- logs/pre-guard.log (import c/pre): "75 failed, 83 passed": 67 behavioural with "the sheet reads ''" (28 hide_or_move + 18 without_the_layer +
  21 cannot_blank) + 7 twins + 1 anchors-once (anchor absent on old CSS: expected). All 83 earlier tests green on the old CSS.
- T (c/T, import c/T): guard + sheets modules "176 passed in 223.67s" (158 + 18; W1-W5 green).
## 16:23-16:29Z — (5) hunt: more hostile shapes of the same class (probe_more.py on c/T; logs/probe-T.out; pol = POLARIS twin, logs/pol.jsonl)
- On the FIXED tree, guard mode (deck, launch) AND lifted empty, each (0,0,1)/(0,0,2) !important: BLANK one sheet (0 strips, '' text) under
  body * transform:translateY(-300in); body>* transform; body>* / body * margin-top:-300in; body * / body>* opacity:0; body>* / body * height:0+overflow
  hidden; body * / body>* content-visibility:hidden; body * font-size:0; body * clip-path:inset(50%); body * filter:opacity(0); body{display:none}.
  SPLIT: body *{break-before:page!important} / break-after -> 3 sheets: [bar] / [NOTICE or NOTHING, 0 strips: an UNMARKED sheet with text] / [bar];
  div{break-before:page} (NOT important) -> 2 sheets [bar+notice] / [bar]; body>*::before{content:'';display:block;height:20in} -> 3 sheets, two blank.
  h5bp print reset (*{background:transparent!important;color:#000!important}) -> text whole, 0 colour strips.
  HELD: body * color:transparent (text still read), body * position:relative top -300in (children static), body * visibility (0,2,1).
  TOGGLE under a force-show: body *{display:inline|contents|block!important} -> the "Nothing" sentence printed beside the notice (still marked twice) = NOTE-A.
- POLARIS (its own harness, /help + /launch, c/pol, 24 passed = all recorded): the SAME shapes fail there too (transform, margin, opacity, height0,
  content-visibility, font0: no bars/no notice; break-before / div break: 3-4 sheets; ::before push 7-8 sheets); POLARIS holds body * display (as R-182 said).
  => LODESTAR is NOT weaker than its POLARIS twin on these: an open property family beyond display/position/visibility. NOTE for the lead (named limit),
  not PRODUCT under R-182's test. No CUI content reaches paper in any of them (the guard's sheet holds only marking + notice).
- The LIFTED K=3 deck (probe_deck.py, c/T): div{break-before:page} and body *{break-before:page!important} -> 3 sheets, faults [] (unchanged);
  body *{display:block!important} -> 14 sheets, 11 blank (P-FIX3 NOTE-A); body *{display:none!important} -> 1 blank sheet (no content).
## 16:26Z — TEXT-B: the POSITIONING comment's lifted limit is imprecise (probe_lim.py, logs/probe-lim.out, c/T)
- Lifted empty + launch: ":root:not(.a)…:not(.e) body *{display:none!important}" (0,6,1, CLASSES ONLY) -> BLANK; (0,7,1) BLANK;
  ":root:not(.a)…:not(.e) body *{visibility:hidden!important}" (0,6,1) -> BLANK; (0,5,1) visibility -> held.
  The comment: "(0,5,2) on the guard, (0,6,2) on its children — so a page rule above that (one id) hides or moves it". True: above (0,5,2) wins
  (the element's display AND every child's VISIBILITY force stand at (0,5,2) — not (0,6,2)). Misleading: "(one id)" — six classes, no id, suffice.
- Guard mode: pos tie (0,2,2) BLANK, vis tie desc (0,2,2) BLANK, vis (0,2,1) held — as the comment says.
## 16:28-16:34Z — archives built in MY copies + the REAL dialog (headed CfT 158, Xvfb, python3.10 -I; driver = P-FIX3's run_arch.py, copied; dlg/)
- c/arT (T): "wrote lodestar/LODESTAR.pyz (1,962,306 bytes, 60 members)", css member == src (e8da3513, 3 child-force lines);
  c/arP (T with P-FIX2's CSS): "(1,961,530 bytes, 60 members)", css 40c53b94 == src, 0 child-force lines.
- On c/arT: test_lodestar_pyz "36 passed"; test_lodestar_py310 (uv 3.10) "11 passed"; page_hygiene (colour census) "13 passed".
- HARNESS RED FIRST: arP, non-Chromium k3, body *{display:none!important}, Letter Default -> 1 sheet mk0 st0 w8 bad=[1] (blank, unmarked).
  Same row on arT -> 1 sheet mk2 st2 notice1 bad=[] (PRODUCT-1 closed, in the real dialog).
- D1 (Chromium path unchanged): lifted k3 Letter Default — arP: 3 sheets mk2 st2 src1 w308/310/290; arT: IDENTICAL (3 sheets mk2 st2 src1 w308/310/290).
  arT lifted k3 A5 None: 3 sheets mk2 st2 src1, bad only by the reader's edge flag (cut0) = the Margins-None edge P-V1 measured.
- My hunt in the real dialog (arT): body *{break-before:page!important} non-Chromium k3 -> 3 sheets: mk1 st1 / mk0 st0 NOTICE1 w24 (UNMARKED sheet) / mk1 st1.
  body *{transform:translateY(-300in)!important} -> 1 blank sheet mk0. Lifted /launch + six-class ":root:not(.a)…:not(.e) body *{display:none!important}"
  (Margins None) -> 1 sheet w0 mk0 (TEXT-B in the real dialog).
## mutants (MY mutator mutrv3.py; copies of T via mk.sh; classify.py = behavioural vs anchor-moved per failure block)
- nChildPlain (child plain selector -> .zz-never): 25F, BEH 21 = descendant position rows x4 pages (12) + no-layer x3 (9); ANC 4.
- nChildPlainPos (child plain's position dropped): BEH 21, the same rows.  nLiftElemPos: BEH 12 (cannot_blank position rows x3 pages incl. body>* absolute).
- nLiftChildDisp (lifted child display not !important): BEH 9 (cannot_blank display rows: descendants, body-class, classes x3 pages).
- nChildPlainDisp (child plain's DISPLAY dropped, position kept): 4F, BEH 0 (ANC 4) -> SURVIVES behaviourally. EQUIVALENT, reason: the id-boosted child
  copy carries the same display:block!important at (1,3,2) > (0,3,2) in the same unlayered cascade, so wherever the plain copy's display would beat a page
  rule the id copy beats it too; both selectors use only CSS3 :not() of simple selectors (no browser parses one and not the other). The plain display
  only matters with the id copy gone — what the twin no-layer-and-id-child-force-removed/classes measures. Same reasoning as P-FIX1's element vForcePlain-display.
- nChildId (id child copy -> .zz-never): BEH 3 = without_the_layer_the_guards_children_still_hold[{deck,one,launch}-classes-out-rank-the-child-force].
- nLiftChildPos: BEH 9 (lifted descendant position rows x3 pages).  nLiftChildSel (lifted child force -> .ls-guard-empty only): BEH 18 (all 18 descendant rows).
- Pre-existing check of the hunt shapes on c/pre (P-FIX2's CSS; logs/probe-pre.out): transform / margin / opacity BLANK, break-before 3 sheets with the
  unmarked notice sheet, div break 2 sheets — IDENTICAL to T: loop 3 neither made nor closed them. Every such sheet holds only marking/notice words (no deck text).
- nChildLayer (layered child copy -> .zz-never): BEH 4 = hide_or_move[{deck,one,launch,empty}-descendants-out-rank-the-guard]; ANC 31 (every NO_LAYER test: the LAYER pin).
- nLiftNotNotice (>:not(.ls-guard-notice) -> >*): BEH 27 incl. W8 test_a_page_with_nothing_to_print_prints_its_marking_and_says_so x6 (the notice printed).
- nTogglePlain (plain child copy >:not(.ls-guard-empty) -> >*): BEH 86 incl. W6 x10 (deck-cui: the sheet reads …GOOGLECHROME.NOTHING… on a GUARDED DECK).
- nNoticeHide (lifted notice hide emptied): BEH 9 incl. W8 x6.
- CSS readers on c/T: launch 5, progress_page 83, server 197, studio_schedule_controls 51 passed.
## 16:45Z — the toggle across a state change, one page (probe_toggle.py, c/T): lifted empty -> [2 strips, NOTHING, no notice]; same page, example
  loaded -> [2 strips, no NOTHING, no notice, slide text]; guard mode empty -> [notice]; example -> [notice] (never NOTHING). HELD.
## NOTE-HARNESS (pre-existing, P-B's sheets module, not loop 3): ps.printed()'s `page.emulate_media(media=None)` does NOT reset the media (Playwright
  Python: None = unchanged; "null" resets). probe_media.py: before [print,screen] = [False, True]; after ps.printed [True, False]; after media="null"
  [False, True]. After a print the page stays in print media (body.ls-app * visibility:hidden): a click after a print times out ("element is not
  visible"). No current test clicks after printing; a later print on the same page starts under print media. Harmless today.
- nToggleId: BEH 72 incl. W6 x10 (NOTHING on a guarded deck).  nToggleLayer: BEH 60 incl. W6 x10 (+31 ANC: LAYER pin).
- nEmptyBase (the base hide of .ls-guard-empty dropped): BEH 51 incl. W6 x10, W7 x4, flip.
- nLiftElemCond (lifted ELEMENT rule's condition always-true, SAME specificity): BEH 14 in the sheets module (W1 "Letter 100 %… not 3", W2, W3, W4,
  W5, one-slide, views x4): the guard sheet on every lifted deck — the toggle's deck-page half, red by name.
- nLiftChildCond (lifted CHILD rule's condition always-true, same specificity): 2F, BEH 0 -> SURVIVES. EQUIVALENT, reason: when the condition is false
  (a lifted page with slides), the guard ELEMENT is display:none (.ls-print-guard{display:none}; its own lifted force keeps the condition — nLiftElemCond),
  so no child renders whatever it is forced to; guard mode is untouched (html.sf-print-marks). P-FIX3's vLiftCond went red only through specificity
  (0,6,2 -> 0,4,2); with specificity kept, the condition alone has no observable effect. Sheets module 18/18 green under it.
## earlier LAW 1 mutants, MY forms (all copies of T; logs/<m>-*.log, import line = own copy each)
- vForcePlain (element plain selector -> .zz-never) BEH 33; vPos BEH 33 (descendant position x12, move_the_guard x9, children no-layer x9, position no-layer x3).
- vForceId (-> .zz-never) BEH 4 (forced_guard no-layer[classes] + children no-layer classes x3). vForceLayer BEH 11 (two-id rows, layer_alone x4).
- mVis BEH 102. mEmpty (condition -> :has(.zz-never), x5) BEH 31 incl. W8 x6 + W9 nothing x4. mGuardInk (economy) BEH 133. m7in BEH 8 (sheets).
- mInk (economy) BEH 10 incl. W5 legible. mMark (data-ls-mark -> data-zz) BEH 1 = follows_the_pages_own_marking_switch.
- mHide (MY form: !important dropped from the 3 hide copies) BEH 2 = cannot_show_what_the_guard_hides[classes,two-ids] ("prints 14 sheets").
- mIdHide (:not(*) appended) BEH 1 = without_the_layer_the_id_boosted_hide_copy_still_holds. mLayerHide BEH 3 (cannot_show[two-ids], layered_hide_alone x2).
- mHideEmpty (v3's form: the 3 hide rules emptied) BEH 8 incl. W6[deck-cui] "prints 4 sheets, not one". mInkZone BEH 3 (W5 one-slide legible, one_slide).
- vFrameAlwaysCui BEH 1 = W7-Unclassified[deck]. vLaunchAlwaysCui BEH 3 (W6/W8/W7 launch-unclassified). mPG BEH 16 (W1-W5). mSel BEH 4, mSelAsync BEH 4 (W12 x4).
- Every mutant log's import line names its own copy (checked by script). 38 mutants: 36 RED BY NAME (behavioural), 2 EQUIVALENT with reasons
  (nChildPlainDisp, nLiftChildCond). No survivor that is not equivalent.
## 17:1xZ — RETURN written (notes/P-RV3-RETURN.md).
