# P-FIX2 notes (loop 2, session 19) 14:08Z-14:50Z. Scratch: scratch/P-FIX2 (mut.py/classify.py = P-RV1's copies). T = wt/PB, edited: ONLY tests/lodestar/test_lodestar_print_guard_browser.py.
RED-BEFORE-GREEN (current 65, copies): vForcePlain 5 failed 60 passed, vPos 5 failed 60 passed; all 5 reds = anchor-moved (test_force_anchors_..._once, layer_alone x4), behavioural 0 -> BOTH SURVIVE.
ADDED (tests only): POSITIONING (3 shapes: absolute / fixed off-sheet body>*, body-class (0,2,1) absolute), FORCE_PLAIN_NO_POSITION, _positioned_faults,
 test_a_page_print_rule_cannot_move_the_guard_off_the_sheet (deck/one/launch x3 = 9), test_without_the_layer_the_position_force_still_holds (3),
 test_mutation_the_position_force_removed_prints_a_blank_unmarked_sheet_by_name (3 x {plain removed, position decl removed} = 6). Module 65 -> 83.
GREEN: ref1 (copy of T) 83 passed.
RED BY NAME (behavioural): vForcePlain 12 (cannot_move_the_guard_off_the_sheet x9 + without_the_layer_position_force x3); vPos 12 (same 12).
 Still red by name: vForceLayer 7 behavioural (hide[...out-ranks-the-guard] x3 + layer_alone x4); vForceId 1 (without_the_layer_the_forced_guard_still_holds[classes-out-rank-the-force]);
 vFrameAlwaysCui 1 ([deck]); vLaunchAlwaysCui 3 (W6[launch-unclassified], W7-Unclassified[launch], W8[launch-unclassified]).
 v3 s7 (13 mutants, both lane P modules, 101 tests): m7in 11F mInk 11F mInkZone 4F mPG 22F mHide 30F mVis 55F mEmpty 10F mMark 1F (follows_the_pages_own_marking_switch) mGuardInk 65F
 mSel 5F mSelAsync 5F (a_selection_is_cleared...[one,deck,launch,pair] + mutation twin) mIdHide 4F mLayerHide 13F -> ALL RED.
TEXT-A: HOSTILE comment "every body child (0,0,2)" -> (0,0,1).
Also changed (text only, lead note): the old mutation twin's docstring sentence "(The PLAIN copy is equivalent to the other two on every shape ...)" became FALSE with the position shapes; reworded to "on every DISPLAY shape ... NOT equivalent on a POSITIONING shape". Module docstring gains a position bullet. 3 '-' lines in the diff vs loop-1 file = these 2 comment/docstring sentences; no assert deleted or changed.
NOTE-B not built: the new POSITIONING comment names the limit (a page rule above (0,2,2) forcing position/visibility moves/blanks the guard, as on POLARIS).
GATE on T: ruff check ., ruff format --check . (2505 files), mypy src/ (195 ok), bandit exit 0. No src / CSS / JS line touched.
