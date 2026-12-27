# P-RV2 RETURN — lane P loop 2 re-verifier (Opus 5.5, effort high), session 19. 2026-12-17T15:07Z. Notes: notes/P-RV2.md (scratch/P-RV2/)
STATUS: FINDINGS. PRODUCT 1 (latent) · TEETH 0 · TEXT 1 · NOTE 2. lead_ruling_needed: PRODUCT-1
HELD:
(1) Diff since P-FIX1's tree (= scratch/P-RV1/c/ref, guard module sha 922c017a == P-FIX2's guard.orig.py): over src tests tools lodestar
    .github .githooks pyproject, ONE file differs: tests/lodestar/test_lodestar_print_guard_browser.py. loop2.diff: +66 / -4 lines.
(2) Anti-weakening: the 4 '-' lines are comment/docstring only (HOSTILE comment (0,0,2)->(0,0,1); the old twin docstring tail, 3 lines).
    No assert, parametrize list or constant removed or changed. Everything else is additions.
(3) Comments true against the CSS (lodestar_studio.css :547-557): the plain copy (:550) holds the guard block's ONLY
    position:static!important; the id-boosted (:553) and @layer (:556) copies carry display only. body>* = (0,0,1); body-class = (0,2,1).
    NOTE-B's position half re-measured on T: ":root:not(#sf-a) body>*{position:absolute!important;top:-300in!important}" -> BLANK
    (deck layer + no-layer, launch). The comment's named limit holds as stated.
(4) Mutants in copies of T (scratch/P-RV2/c/<m>). I wrote my own regex mutator (mut2.py) for the position mutants, separate from
    P-RV1's mut.py. Results on the guard module (83 tests), behavioural reds by name:
    ref: 83 passed.
    vForcePlain: 12. vPos: 12. Both = cannot_move_the_guard_off_the_sheet[{deck,one,launch}-{absolute,fixed,body-class}] (9)
    + without_the_layer_the_position_force_still_holds (3). My EXTRA vPosNoImp (no !important) and vPosRel (relative!important):
    the same 12 each.
    vForceLayer: 7. vForceId: 1. vFrameAlwaysCui: 1 ([deck]). vLaunchAlwaysCui: 3.
    v3 §7's 13 on both modules (101 tests): ALL RED BY NAME (behavioural counts: m7in 8, mInk 10, mInkZone 3, mPG 22, mHide 18,
    mVis 55, mEmpty 10, mMark 1, mGuardInk 65, mSel 4, mSelAsync 4, mIdHide 1, mLayerHide 3). Sheets module on ref: 18 passed.
(5) Gate on T: ruff check . clean; ruff format --check . 2505 files formatted. mypy and bandit not re-run: src is byte-identical to
    P-FIX1's tree, where P-RV1 ran them (195 ok, exit 0).
FINDINGS:
- PRODUCT-1 (LAW 1, LATENT: no current page rule reaches it; the R-70 class's specificity, (0,0,1)): a DESCENDANT page print rule blanks
  LODESTAR's guard on T. Reproducer: scratch/P-RV2/probe_more.py run in c/ref (a copy of T), output probe_more-ref.out.
  "body *{display:none!important}" and "body *{position:absolute!important;top:-300in!important}" -> ["the sheet reads ''","0 strips read
  the marking, not 2"] on deck (with and without @layer) and launch. Controls in the same run: body>* display / position -> [] (OK).
  Mechanism: the three force copies hold the guard ELEMENT. Its bars and notice are its CHILDREN (print_guard: div.ls-mark-bar,
  p.ls-guard-notice, p.ls-guard-empty, div.ls-mark-bar), and only their visibility is forced.
  POLARIS HOLDS the display half. Its bars and notice are text in body children. POLARIS's own _open/_judge, scratch test in c/ref only:
  /help and /launch, "body *{display:none!important}" PASS. So LODESTAR is weaker than POLARIS here.
  Lead: either build it (a CSS change that forces the guard's children; ls-guard-empty's toggle needs care) or disclose it with NOTE-B.
- TEXT-1: the new POSITIONING comment's limit ("a page rule above (0,2,2) forcing position or visibility moves/blanks the guard, as on
  POLARIS") says too little. It implies rules at or below (0,2,2) are held, but the (0,0,1) descendant rules above are not. Its "as on
  POLARIS" also undersells POLARIS's gap (NOTE-1). Whatever PRODUCT-1's ruling, re-word it to match.
- NOTE-1 (POLARIS, outside lane P's files; POLARIS is paused): POLARIS's guard has NO position force. "body>*{position:absolute!important;
  top:-300in!important}" (0,0,1) and the body * twin, /help + /launch, Letter -> ['no marking bar at the top of the sheet','no marking
  bar at the bottom of the sheet','no notice on the sheet']. This is TEETH-A's class as a T-level gap on POLARIS (latent). For the ADR
  and the lead.
- NOTE-2 (on P-FIX2's LEAD-NOTE-1): the reworded twin docstring ("on every DISPLAY shape ... NOT equivalent on a POSITIONING shape") is
  TRUE. vForcePlain is red on exactly the position witnesses and only anchor-red on the display ones. Keep the new wording. The '-' count
  is 4 lines (3 docstring + 1 comment), not 3. That is trivial.
UNVERIFIED: non-Chromium browsers (the harness simulates one in Chromium 158); the real print dialog for PRODUCT-1 (measured via page.pdf,
the module's own route); the full pytest suite (not run; only the guard and sheets modules).
