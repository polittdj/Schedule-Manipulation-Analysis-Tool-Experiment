# P-RV1 RETURN — lane P fix round, re-verifier (Opus 5.5, effort high), session 19. 2026-12-17T14:08Z. Notes: notes/P-RV1.md (scratch/P-RV1/)
STATUS: FINDINGS. PRODUCT 0 · TEETH 1 · TEXT 1 (nit) · NOTE 3. lead_ruling_needed: TEETH-A
HELD:
(1) Diff: pb = git archive f197e16 + `git apply` wip/P-B.patch (clean). diff -rq T vs pb (src tests tools lodestar .github .githooks docs
    pyproject): exactly 6 files differ: ci.yml, lodestar/README.md, lodestar_launch.py (docstring only), test_lodestar_launch.py (docstring),
    test_lodestar_server.py (one comment), test_lodestar_print_guard_browser.py (additions + the W7 bullet). The other build files are P-B's bytes.
(2) The 24 new witnesses: T 65 passed; P-B only + T's module 24 passed; T0 35bb85e + modules 24 failed (no guard: "reading 'matches'" of null,
    W7-Unclassified "the sheet reads ''"). With P-B's own module, vForceId / vForcePlain / vFrameAlwaysCui 41 passed, vForceLayer only 3
    anchor-moved reds: P-V1's TEETH-1/2 reproduced before the fix.
(3) Mutants in copies (my own mutator), behavioural reds by name: vForceLayer 7 (cannot_hide_the_guard[deck/one/launch-out-ranks-the-guard]
    + layer_alone x4); vForceId 1 (without_the_layer_the_forced_guard_still_holds[classes-out-rank-the-force]); vFrameAlwaysCui 1
    (..._unclassified_session_prints_the_unclassified_marking[deck]); vLaunchAlwaysCui 3. v3 §7's 13 all RED BY NAME on both modules (83).
(4) Anti-weakening: no assert deleted or changed; test hunks are docstring/comment lines and additions only.
(5) ci.yml: the browser job's step == the test job's (and the floor job's) 5 lines exactly. Readers one per run: audit 3 passed 9 xfailed (T);
    browser_resolver 5; parity_tolerance_ledger 7; print_marking_ci_wiring 10; workflow_action_pins 8; installers 74 passed + 1 = stale
    wheel (REBUILD NEEDED). browser_modules.py lists both lane P modules.
(6) TEXT-2/3 TRUE (request census: /launch, /onepager, /onepager-compare load printguard.js + LODESTAR's own files only). TEXT-1 re-measured.
    Statics on a copy of T: ruff clean, 2502 (+3 intake) formatted, mypy 195 ok, bandit 0. pyz on T 4 lockstep reds; rebuilt copy 36 passed.
FINDINGS:
- TEETH-A (LAW 1; ADR-0564: a survivor reopens the stage): vForcePlain is NOT equivalent. P-FIX1's proof covered only the 4 display shapes.
  The plain force copy holds the guard's ONLY `position:static!important`. Reproducer: scratch/P-RV1/probe_pos.py run in c/ref, c/vForcePlain and
  c/vPos (deck + launch, with and without @layer). Page print rule "body>*{position:absolute!important;top:-300in!important}" (also the fixed
  version and a body-class (0,2,1) version): T OK in 12/12 rows; vForcePlain and vPos ["the sheet reads ''", "0 strips read the marking, not 2"]
  in 12/12 = ONE BLANK UNMARKED sheet. Both pass the 65-test module (5 anchor-only reds). Lead: add a positioning HOSTILE shape (red by name
  on vForcePlain/vPos), or rule it unreachable on real inputs (P-V1's vPos NOTE). The display shapes are equally unreachable today.
- TEXT-nit: the new HOSTILE comment says body>* is (0,0,2); it is (0,0,1) (POLARIS's says (0,0,1)); spec.py: a tie with `html *` -> later wins;
  the control shows a (0,0,2) rule wins. No assert uses it.
- NOTE-A (TEXT-1, settles P-FIX1 NOTE-1): REAL dialog, Ctrl+P, #lsTitle selected (scripted and real click + Ctrl+A), example and k3:
  inside beforeprint after printguard [0,0]; at afterprint the box is [0,12] again (the browser gives it back); after 0.8 s / 2.8 s
  [0,12] sel 12; selectionOnly FALSE (not offered); 1 sheet mk [2] / 3 sheets mk [2,2,2]. Control T0: OFFERED, 1 sheet mk [0], 8 words.
  The README sentence is TRUE. Its "can still be selected" is loose: what was measured is "stays selected". The wording is the operator's.
- NOTE-B (a T-level bound, not a mutant): ":root:not(#sf-a):not(#sf-b) body *{visibility:hidden!important}" blanks the guard on T with
  and without @layer. The visibility and position forces are held one way only (0,2,2). POLARIS has the same scope (R-70 covers display).
  For the lead and P-V2.
- NOTE-C: REBUILD NEEDED at carry-in is confirmed: pyz (4 lockstep reds; 1,961,530 bytes, 60 members, 36 passed rebuilt) and the wheel + nine installers.
UNVERIFIED: the real CI runner (JDK step effect not simulated by me); non-Chromium browsers; printers.
