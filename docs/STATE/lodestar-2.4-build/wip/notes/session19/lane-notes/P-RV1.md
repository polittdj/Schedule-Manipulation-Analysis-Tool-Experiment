# P-RV1 notes (re-verifier, lane P fix round, session 19)
start 13:26:50Z
## (1) diff — S=scratch/P-RV1, pb = git archive f197e16 + `git apply` wip/P-B.patch (sha256 81c62cac…, APPLIED clean)
diff -rq T vs pb over src tests tools lodestar .github .githooks docs pyproject.toml: exactly 6 files differ:
ci.yml, lodestar/README.md, web/lodestar_launch.py, tests/lodestar/{test_lodestar_launch.py,test_lodestar_server.py,test_lodestar_print_guard_browser.py}.
Every other of the 16 build files byte-identical to P-B.patch's. lodestar_launch.py hunk = docstring lines only; launch/server test hunks = docstring/comment only.
ci.yml: +6 lines in `browser` job after "Install (package + dev toolchain + browser)", before the census step. The step's 5 lines are
identical (python list compare) to the `test` job's (:59) and the `floor` job's (:330) copies.
## (4) anti-weakening — every hunk under tests/ read (T vs pb): test_lodestar_launch.py = module docstring only; test_lodestar_server.py
= one comment (:463) only; test_lodestar_print_guard_browser.py = 2 '-' lines total in the diff: the W7 docstring bullet's tail
"guard's sheet." (re-worded, extended) + the header; everything else ADDED (R-70 section: HOSTILE, _ADD_HOSTILE, FORCE_*, 5 test fns;
W7 Unclassified fn). No assert deleted or changed. No other test file differs from P-B.patch.
## (6) TEXT-2 / TEXT-3 — request census (census.py, headless, c/ref = copy of T, in-process server):
/launch, /onepager, /onepager-compare each load /static/printguard.js + lodestar_* + fonts only; grep of every STATIC_ASSETS name
in non-lodestar src: only printguard.js has POLARIS referrers (chrome.py, base.css, launch.py) -> exactly ONE Polaris² file. TEXT-2's
docstring, TEXT-3's comment + docstring: TRUE. printguard.js unchanged vs f197e16 (git diff empty for it).
## (5) CI-1 — step words: the browser job's 5 step lines == the test job's (:59) == the floor job's (:330) (python list compare).
ci.yml readers (grep tests tools 'ci.yml|.github|workflows'): one file per run.
 on c/full (copy of T, no .git): audit 3 passed 2 skipped 7 xfailed; browser_resolver 5 passed; parity_tolerance_ledger 7 passed;
 print_marking_ci_wiring 10 passed; workflow_action_pins 8 passed; installers 5 failed (4 = `git rev-parse` in a no-git copy, env).
 on T itself (PYTHONDONTWRITEBYTECODE=1, -p no:cacheprovider; git status count unchanged 17): audit "3 passed, 9 xfailed";
 installers "1 failed, 74 passed" = test_embedded_wheel_is_in_lockstep_with_the_source_tree = REBUILD NEEDED (expected, carry-in).
tools/browser_modules.py census on T lists both lane P modules (CI's browser job runs them; a skip there fails the job).
## (6) TEXT-1 harness red (control): base0 = copy of T0 35bb85e (no printguard). sel_rv1.py, REAL dialog, REAL Ctrl+P:
 base-ex-scripted / base-ex-keys: #lsTitle [0,12] before -> ticket selectionOnly TRUE (OFFERED) -> 1 sheet mk [0] 8 words (blank,
 unmarked); title selection [0,12] at every listener and after. The harness SEES the offered box.
 T (c/ref), 4 runs, 0 flake/error (dlg/log-ref.jsonl, 13:32-13:34Z): ex-scripted, ex-keys (real click + XTEST Ctrl+A in the box), k3-scripted,
 k3-keys: #lsTitle [0,12] / [0,9] before; beforeprint-first (listener registered BEFORE printguard's) [0,12]; beforeprint-last
 (registered after load) [0,0] sel 0 = CLEARED inside beforeprint; afterprint-first already [0,12] again (the browser gave it back
 during the print, no script did); after 0.8 s and 2.8 s [0,12] sel 12 (focus still #lsTitle). Ticket selectionOnly FALSE (NOT offered)
 in all 4; example 1 sheet mk [2] 170 words; k3 3 sheets mk [2,2,2] ~300 words.
 => README TEXT-1: "Just before it prints, the page clears any text you have selected" TRUE; "does not offer Selection only" TRUE;
 "text selected inside a slide-title box can still be selected after the print, and the box is not offered then either" — TRUE but
 loose: the measured fact is that the box's text IS STILL SELECTED after the print (given back by the browser before afterprint).
 P-FIX1's synthetic probe (dispatch only) could not see the browser's give-back; the real dialog settles NOTE-1.
## (2) the new witnesses (24 = 12 hostile + 3 no-layer + 4 layer-alone + 2 mutation twins + anchors-once + 2 W7-Unclassified):
 T (c/ref): whole guard module "65 passed in 59.22s".
 P-B only + T's new module (c/refpbnew): "24 passed, 41 deselected" (the fix adds tests only; the CSS they hold is P-B's).
 base0 (T0 35bb85e + both lane P modules): "24 failed" — hostile 12 "Cannot read properties of null (reading 'matches')" (no guard);
 the W7 Unclassified [deck]/[launch] "the sheet reads ''" + "0 strips"; the rest anchor-moved (no guard CSS) — RED where the guard is absent.
 P-B only with P-B's OWN module (41): vForceId "41 passed"; vForcePlain "41 passed"; vFrameAlwaysCui "41 passed"; vForceLayer "3 failed"
 all 3 = "the mutation's anchor moved" (LAYER anchor of the hide twins), not behaviour => before the fix vForceLayer/vForceId/vFrameAlwaysCui
 SURVIVED (P-V1's TEETH-1/2 reproduced).
## (3) the verifier's mutants on copies of T (my own mutator mut.py, written apart from P-FIX1's), full guard module (65), classify.py
 splits behavioural reds from "anchor moved" reds:
 vForceLayer: 16 failed, BEHAVIOURAL 7 by name: cannot_hide_the_guard[{deck,one,launch}-out-ranks-the-guard] + layer_alone_holds_the_guard[4 shapes]
 vForceId: 7 failed, BEHAVIOURAL 1: test_without_the_layer_the_forced_guard_still_holds[classes-out-rank-the-force]
 vFrameAlwaysCui: 1 failed, BEHAVIOURAL: test_with_scripting_off_an_unclassified_session_prints_the_unclassified_marking[deck]
 vLaunchAlwaysCui: 3 failed BEHAVIOURAL: W6[launch-unclassified], W7-Unclassified[launch], W8[launch-unclassified]
 vForcePlain: 5 failed, behavioural 0 (anchor-only 5) = SURVIVES the module. vPos (only `position:static!important` dropped): 5 failed, 0 behavioural = SURVIVES.
## EQUIVALENCE ATTACK on vForcePlain (P-FIX1 said EQUIVALENT on a 24-row DISPLAY matrix) — probe_pos.py, same helpers as the module
 (_page_case, serving, NOT_CHROMIUM, guard_faults), deck + launch, with and without @layer, a page print rule added adopted:
 "body>*{position:absolute!important;top:-300in!important}" (0,0,1), the fixed twin, and "body.sf-hostile>:not(.sf-hostile-keep){position:absolute...}" (0,2,1):
   T (c/ref): OK in all 12 rows.  vForcePlain AND vPos: ["the sheet reads ''", "0 strips read the marking, not 2"] in all 12 rows.
 => vForcePlain is NOT equivalent: the plain copy carries the guard's ONLY position force; removed, a positioning page rule prints ONE
    BLANK UNMARKED sheet where T prints the marked guard sheet. A LAW 1 survivor (ADR-0564: reopens unless equivalent or unreachable).
 Controls in the same probe: "body>*{display:none!important}" OK on all three; "body *{visibility:hidden!important}" OK on all three.
 T-LEVEL BOUND seen (NOT a mutant): ":root:not(#sf-a):not(#sf-b) body *{visibility:hidden!important}" (2,1,1) blanks the guard on T too,
 with AND without @layer (the visibility force is held one way only, 0,2,2; POLARIS's base.css holds display three ways and has no
 visibility force — the R-70 class as ruled covers display). NOTE for the lead / P-V2.
## statics on c/full (copy of T; src identical): ruff check "All checks passed!"; ruff format --check "2502 files already formatted" (+3 under
 the symlinked intake = P-FIX1's 2505); mypy "Success: no issues found in 195 source files"; bandit exit 0.
## other README readers (not in P-FIX1's list), c/full: tests/reports/test_workbook_marking.py "12 passed"; frame_browser -k "every_export or
 old_tour" "2 passed"; test_lodestar_surface_uid.py "26 passed". No test pins the TEXT-1 sentence (grep 'Selection only|clears any text').
## TEXT nit: the new HOSTILE comment (guard module, R-70 section) says "every body child (0,0,2)"; POLARIS's says (0,0,1). spec.py (Chromium):
 "body>*{red} html *{blue}" -> blue (a tie at (0,0,1), later wins); control "html body>*{red} html *{blue}" -> red (a (0,0,2) earlier
 beats a (0,0,1) later: the check can tell). So body>* is (0,0,1): the comment's number is wrong (no assert depends on it).
## REBUILD NEEDED confirmed: T test_lodestar_pyz "4 failed, 32 passed" (byte_identical, members_allowlist, exactly_60_members,
 static_members == served); c/pyz (copy of T, build_lodestar.py): "wrote lodestar/LODESTAR.pyz (1,961,530 bytes, 60 members)" -> "36 passed".
 T test_installers: test_embedded_wheel_is_in_lockstep_with_the_source_tree red = wheel + nine installers REBUILD NEEDED.
## (3) v3 section 7 mutants, copies of T, BOTH lane P modules (83), logs/<m>-v3.log, classify.py — ALL RED BY NAME (behavioural):
 m7in 8 (deck_of_three, schedules_deck [Java twin RAN], unclassified/compare k3+pair, k_marked_sheets x4); mInk 10 (+ every_strip_is_legible[deck-*]);
 mInkZone 3 (one_slide_prints_one_marked_sheet, legible[one-cui/one-unclassified]); mPG 22; mHide 9 (W6 deck/one/pair x2, follows_switch, cannot_show x2);
 mVis 43; mEmpty 10; mMark 1 (test_the_guard_follows_the_pages_own_marking_switch); mGuardInk 53; mSel 4 + mSelAsync 4
 (a_selection_is_cleared_before_the_print_is_laid_out[one,deck,launch,pair]); mIdHide 1 (without_the_layer_the_id_boosted_hide_copy_still_holds);
 mLayerHide 3 (cannot_show[two-ids], layered_hide_alone[classes,two-ids]). ref sheets module "18 passed" (Java twin ran, not skipped).
## RESULT 14:07Z. Findings: TEETH-A (vForcePlain / vPos survive, NOT equivalent: positioning page rule); NOTE visibility two-id bound on T;
 TEXT nit HOSTILE comment (0,0,2); NOTE TEXT-1 measured true (wording loose); NOTE REBUILD NEEDED confirmed.
