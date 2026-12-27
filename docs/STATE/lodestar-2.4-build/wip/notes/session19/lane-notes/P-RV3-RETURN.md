# P-RV3 RETURN — lane P loop 3 RE-VERIFIER (Opus 5.5 high), session 19, 2026-12-17. Notes: notes/P-RV3.md. Scratch: scratch/P-RV3/. Edited nothing tracked.
STATUS: FINDINGS (one TEXT, NOTES). No PRODUCT, no TEETH. lead_ruling_needed: none (NOTE-1 is offered for a ruling if the lead wants one).

(1) THE DIFF, against MY OWN baseline: git archive f197e168 + git apply P-B.patch + P-RV1/guard.diff + P-RV2/loop2.diff == P-FIX3's c/ref0 (module
and CSS cmp-equal). T vs that baseline: only P-FIX1's five files + lodestar_studio.css + the guard module; T vs P-FIX2's tree: ONLY the CSS (+47/-2, the
guard block) and the guard module (+218/-9). Read whole. Specificities recomputed by hand: child plain (0,3,2), id (1,3,2), lifted element (0,5,2),
lifted child (0,6,2). Anti-weakening: the 9 removed lines are docstring/comment; LAYER gains two string lines, old text kept in a comment (R-182). No
assert or parametrize list deleted or changed. ruff check "All checks passed!", ruff format "2505 files already formatted" on T. mypy/bandit NOT re-run:
no .py under src changed in loop 3 (diff-verified).

(2) WITNESSES RED BEFORE, GREEN AFTER: c/pre (T with P-FIX2's CSS; LAYER reverted in the copy only): "75 failed, 83 passed" = 67 behavioural
"the sheet reads ''" (28 hide_or_move + 18 no-layer + 21 cannot_blank) + 8 anchor (twins/anchors-once: CSS absent). c/T: guard + sheets "176 passed".

(3) MUTANTS, MY mutator (scratch/P-RV3/mutrv3.py, forms differ from P-FIX3's), 38, each in its own copy, classified behavioural vs anchor-moved:
- loop 3: nChildPlain 21, nChildPlainPos 21, nChildId 3, nChildLayer 4, nTogglePlain 86 / nToggleId 72 / nToggleLayer 60 (each incl. W6[deck-*]: "Nothing on
  this page prints" on a GUARDED DECK), nEmptyBase 51, nLiftElemPos 12, nLiftChildDisp (display not !important) 9, nLiftChildPos 9, nLiftChildSel 18,
  nLiftNotNotice 27 (W8 x6), nNoticeHide 9 (W8 x6), nLiftElemCond (condition always-true at the SAME specificity) 14 in the sheets module (W1 "4 sheets").
- EQUIVALENT (printed reasons, notes): nChildPlainDisp (the id copy carries the same display at (1,3,2) in the same cascade); nLiftChildCond (same
  specificity, condition always-true: 0 behavioural — the guard ELEMENT is display:none on a lifted page with slides, so its children cannot render;
  P-FIX3's vLiftCond was red only through the specificity drop).
- earlier: vForcePlain 33, vPos 33, vForceId 4, vForceLayer 11, vFrameAlwaysCui 1, vLaunchAlwaysCui 3, m7in 8, mInk 10, mInkZone 3, mPG 16, mHide
  (non-important form) 2 + mHideEmpty (v3 form) 8, mVis 102, mEmpty 31, mMark 1, mGuardInk 133, mSel 4, mSelAsync 4, mIdHide 1, mLayerHide 3. ALL RED BY NAME.

(4) THE TOGGLE AND THE CHROMIUM PATH: one page, lifted: empty -> [2 strips, NOTHING, no notice]; example loaded -> [no NOTHING, no notice]; guard mode
empty and example -> notice, never NOTHING. W1-W5 18/18. REAL DIALOG (my archives in copies: arT 1,962,306 B css e8da3513 == src; arP 1,961,530 B css
40c53b94; python3.10 -I; headed CfT 158): harness RED first — arP, non-Chromium k3 + body *{display:none!important}: 1 sheet mk0 st0; arT the same row:
mk2 st2 notice1. D1 lifted k3 Letter Default: arP and arT IDENTICAL (3 sheets, mk2 st2 src1 each, words 308/310/290). A5 None: 3 sheets mk2 src1 (edge flag
only). On arT: test_lodestar_pyz 36 passed, test_lodestar_py310 11 passed, page_hygiene 13 passed. c/T: launch 5, progress_page 83, server 197,
schedule_controls 51 passed.

FINDINGS
- TEXT-B (the guard module's POSITIONING comment, loop 3's own words): "the nothing-to-print sheet (W8) is held by ONE unlayered copy — (0,5,2) on the
  guard, (0,6,2) on its children — so a page rule above that (one id) hides or moves it." Measured (probe_lim.py, c/T): ":root:not(.a)…:not(.e) body
  *{display:none!important}" (0,6,1), CLASSES ONLY, blanks the lifted empty studio and /launch (headless, and in the REAL dialog on arT: 1 sheet, 0 words);
  the same at visibility:hidden (0,6,1) blanks it; (0,5,1) visibility is held. True: above (0,5,2) wins. Not true: "(one id)" — six classes suffice; and
  the children's VISIBILITY force stands at (0,5,2), not (0,6,2). Fix: words only, e.g. "(0,5,2) on the guard and its children's visibility, (0,6,2) on
  their display and position — so a page rule above (0,5,2) (six classes are enough; no id needed) hides it".
- NOTE-1 (the hunt, same class, PRE-EXISTING, POLARIS identical): on T a (0,0,1)/(0,0,2) !important page print rule on a property the guard does not force
  blanks or splits its sheet: transform:translateY(-300in), margin-top:-300in, opacity:0, height:0+overflow:hidden, content-visibility:hidden, font-size:0,
  clip-path, filter:opacity(0), a ::before push; and break-before/after:page — body *{break-before:page!important} prints 3 sheets [bar] / [NOTICE, 0
  marking] / [bar] (REAL dialog, arT: mk1 / mk0 notice1 / mk1); div{break-before:page}, NOT !important, prints 2 sheets. Same on P-FIX2's tree; same on
  POLARIS (its own harness, /help + /launch: no bars or notice, or 3-8 sheets). No deck text reaches paper in any of them; the lifted K=3 deck holds under the
  break rules. Under R-182's test LODESTAR is not weaker than its POLARIS twin, so a named limit for the ADR unless the lead rules the family in (the remedy
  would be more forced declarations on the guard and its children: transform/margin/opacity/height/break-*).
- NOTE-2: P-FIX3's NOTE-A reproduced: body *{display:inline|contents|block!important} prints "Nothing on this page prints" beside the notice (still marked twice).
- NOTE-3 (pre-existing harness, P-B's sheets module): ps.printed()'s emulate_media(media=None) does NOT reset (Playwright Python: None = unchanged, "null"
  resets): matchMedia print [False] -> after printed [True]; a click after a print times out. No current test depends on it; harmless today.
- NOTE-4 (cosmetic): one line of the new CSS comment runs 138 characters where the block wraps at about 100.
- UNVERIFIED: real non-Chromium browsers (simulated); the full pytest suite (not run); test_lodestar_studio_browser / page_space_browser (P-FIX3 ran them, I did not).
- REBUILD NEEDED at carry-in (the CSS ships in LODESTAR.pyz).
