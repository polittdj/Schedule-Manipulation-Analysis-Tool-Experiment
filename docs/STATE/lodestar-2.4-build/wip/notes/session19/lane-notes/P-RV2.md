# P-RV2 notes (loop 2 re-verifier, Opus 5.5 high, session 19). Start 14:41Z. Scratch: scratch/P-RV2/. Edits nothing tracked.
## (1) diff since P-FIX1's tree. P-FIX1 tree = scratch/P-RV1/c/ref (P-RV1's own copy of T at 13:29Z; its guard module sha 922c017a == P-FIX2's guard.orig.py).
diff -rq T vs c/ref over src tests tools lodestar .github .githooks pyproject: ONE file differs: tests/lodestar/test_lodestar_print_guard_browser.py. (docs: git status of T shows no docs change.)
loop2.diff (scratch/P-RV2/loop2.diff): 66 '+' lines, 4 '-' lines: HOSTILE comment (0,0,2)->(0,0,1); the old mutation-twin docstring tail (3 lines) reworded. No assert line removed/changed.
CSS read (lodestar_studio.css 547-557): the ONLY position:static!important in the guard block = the plain copy (:550); id-boosted (:553) and @layer (:556) carry display only. Comment's claims match the CSS.
## (A) anti-weakening: loop2.diff read whole. '-' lines = 4, all comment/docstring: HOSTILE comment "(0,0,2)" -> "(0,0,1)"; the twin docstring's
 "(The PLAIN copy is equivalent to the other two on every shape, with and without the layer: removed, the same sheets print.)" -> reworded
 to DISPLAY-only + "NOT equivalent on a POSITIONING shape". No assert, no parametrize list, no constant removed or changed. Additions only otherwise.
 The reword is TRUE (the old sentence was false after P-RV1's measure; my vForcePlain run below). ruff check / format on the module clean.
## (B) T-level probe beside the witnessed shapes (scratch/P-RV2/probe_more.py on c/ref = copy of T; probe_more-ref.out), 14:45Z:
 controls (witnessed shapes) OK: body>* position abs / body>* display:none -> [] on deck (layer + no-layer) and launch.
 pos-above-022 ":root:not(#sf-a) body>*{position:absolute!important;top:-300in!important}" -> BLANK ["the sheet reads ''","0 strips..."] deck x2, launch:
   the new POSITIONING comment's named limit (a rule above (0,2,2) forcing position moves the guard) is TRUE as stated.
 NEW, BELOW (0,2,2): "body *{display:none!important}" (0,0,1) -> BLANK on deck (layer AND no-layer) and launch.
                     "body *{position:absolute!important;top:-300in!important}" (0,0,1) -> BLANK on deck (both) and launch.
   Mechanism (CSS read): the force rules hold the guard ELEMENT; its bars/notice are the guard's CHILDREN (lodestar_shell.print_guard: div.ls-mark-bar,
   p.ls-guard-notice, p.ls-guard-empty, div.ls-mark-bar) and only their VISIBILITY is forced (`body>.ls-print-guard *{visibility:visible!important}`).
   A (0,0,1) descendant rule hides/moves them: the layer does not help (it holds display on the guard element only).
 POLARIS comparison (scratch probe tests/web/test_zz_rv2_polaris_probe.py in c/ref ONLY, POLARIS's own _open/_judge/_ADD_HOSTILE): /help and /launch, Letter:
   body>*{display:none} PASS, body *{display:none} PASS (POLARIS's bars + notice are text nodes of body children: held by its (0,2,2)/(1,2,2)/layer force);
   body>*{position:absolute;top:-300in} FAIL and body *{position...} FAIL: ['no marking bar at the top of the sheet','no marking bar at the bottom of the sheet','no notice on the sheet']
   => POLARIS has NO position force on .sf-print-guard (and only a (0,2,2) relative!important with a NON-important top:auto on .cui-banner): a POLARIS-side
   analogue of TEETH-A at T level (POLARIS is paused; out of lane P's files). LODESTAR is STRONGER than POLARIS on position (body>*), WEAKER on descendant display.
 So "as on POLARIS" in the new comment is true for its stated (>0,2,2) bound but understates: POLARIS is moved at (0,0,1).
## (C) mutants, copies of T (scratch/P-RV2/c/<m>, mk.sh; MY mutator mut2.py (regex on the plain force rule) for vForcePlain / vPos + two extra
 position mutants; P-RV1's mut.py for the rest), guard module (83), logs/<m>-g.log, classify.py (behaviour vs anchor-moved):
 ref (copy of T): 83 passed.
 vForcePlain 23F: BEHAVIOURAL 12 = cannot_move_the_guard_off_the_sheet[{deck,one,launch}-{absolute,fixed,body-class}] x9 + without_the_layer_the_position_force_still_holds x3; 11 anchor-only.
 vPos 23F: the same 12 behavioural by name.
 EXTRA (mine) vPosNoImp (position:static without !important) 23F: same 12; vPosRel (position:relative!important) 23F: same 12.
 vForceLayer 19F: behavioural 7 (cannot_hide[deck/one/launch-out-ranks-the-guard] + layer_alone x4). vForceId 7F: behavioural 1
 (without_the_layer_the_forced_guard_still_holds[classes-out-rank-the-force]). vFrameAlwaysCui 1F: W7-Unclassified[deck] by name.
 vLaunchAlwaysCui 3F behavioural: W6[launch-unclassified], W7-Unclassified[launch], W8[launch-unclassified].
## (D) v3 section 7's 13, copies of T, BOTH lane P modules (101), logs/<m>-v3.log — ALL RED BY NAME (behavioural):
 m7in 11F (8 beh); mInk 11F (10); mInkZone 4F (3: one_slide_prints_one_marked_sheet + legible[one-cui/one-unclassified]); mPG 22F (22);
 mHide 30F (18); mVis 55F (55); mEmpty 10F (10); mMark 1F (follows_the_pages_own_marking_switch); mGuardInk 65F (65);
 mSel 5F / mSelAsync 5F (selection_is_cleared[one,deck,launch,pair]); mIdHide 4F (without_the_layer_the_id_boosted_hide_copy_still_holds);
 mLayerHide 13F (cannot_show[two-ids], layered_hide_alone[classes,two-ids]). ref sheets module 18 passed. Every log's import line = its own copy.
## (E) gate on T: ruff check . "All checks passed!"; ruff format --check . "2505 files already formatted"; git status 17 entries (unchanged).
 mypy / bandit NOT re-run: src identical to P-FIX1's tree (diff (1)), P-RV1 ran both on that src (195 ok / exit 0).
## RESULT 15:07Z: loop 2 HOLDS on its own terms (diff, anti-weakening, vForcePlain/vPos + 2 extra position mutants red by name x12, all
 earlier mutants red by name, comment numbers true). NEW: PRODUCT-1 latent (body * display/position (0,0,1) blanks the guard on T);
 TEXT-1 (the POSITIONING comment's limit understates); NOTE-1 POLARIS has no position force; NOTE-2 LEAD-NOTE-1 reword is true.
