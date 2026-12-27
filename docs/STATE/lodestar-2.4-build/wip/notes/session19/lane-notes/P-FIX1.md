P-FIX1 started Thu Dec 17 12:57:57 UTC 2026
## TEETH-1 step a: mutants survive (red-before-green on the mutant), $S=scratch/P-FIX1, copies c/<name>, logs res-<name>-old.log
Mutants (mutate.py): vForcePlain (plain `body>.ls-print-guard{display:block;visibility;position}` rule removed), vForcePlainDisplay (its display decl only),
vForceId (id-boosted force rule removed), vForceLayer (the @layer force line removed; layer hide line kept).
Guard module (41 tests), current: vForcePlain 41 passed; vForcePlainDisplay 41 passed; vForceId 41 passed; vForceLayer 3 failed / 38 passed,
the 3 reds = "the mutation's anchor moved in lodestar_studio.css" (the existing hide-copy twins' LAYER anchor), NOT behaviour => survives.
## TEETH-1/2 witnesses added (tests/lodestar/test_lodestar_print_guard_browser.py, ADD only): R-70 class section (HOSTILE 4 shapes, 5 test fns,
24 tests incl. W7-Unclassified deck+launch). GREEN on T: "24 passed, 41 deselected" (new-T.log).
Mutants in fresh copies (c/<m>), full guard module (65 tests), res-<m>-new.log:
- vForceLayer: 16 failed; BEHAVIOURAL red by name: test_a_page_print_rule_cannot_hide_the_guard[{deck,one,launch}-out-ranks-the-guard] (rest = anchor-moved).
- vForceId: 7 failed; BEHAVIOURAL red by name: test_without_the_layer_the_forced_guard_still_holds[classes-out-rank-the-force] (rest anchor-moved).
- vForcePlain: only anchor reds => EQUIVALENT. Printed reason: 24-row matrix {layer,no-layer} x {deck,one,launch} x 4 shapes, fault lists
  byte-identical T vs vForcePlain and vForcePlainDisplay (probe_equiv.py, equiv-*.json; `cmp` silent => IDENTICAL). The id-boosted copy (1,2,2) covers every shape the plain
  (0,2,2) covers; the plain's visibility/position were already shown equivalent (P-V1 vPos/vSelfVis).
- vFrameAlwaysCui: 1 failed: test_with_scripting_off_an_unclassified_session_prints_the_unclassified_marking[deck] (BY NAME).
- vLaunchAlwaysCui: 3 failed: ..._unclassified_session_...[launch] + (already) W6 [launch-unclassified] + W8 [launch-unclassified]: did NOT survive before; new row added too.
## CI-1: .github/workflows/ci.yml `browser` job gains the test job's step (name "A JDK only root can change (ADR-0550's amendment, C5)", the 3-line comment, run `sudo chmod -R go-w /usr/lib/jvm`),
placed right after "Install (package + dev toolchain + browser)" and before the census test step. diff of its 6 lines vs the test job's: STEP-IDENTICAL.
ci.yml readers (grep tests/ tools/ "ci.yml"), one file per run on T: test_audit_20260923_tst 3 passed 9 xfailed; test_parity_tolerance_ledger 7 passed;
test_print_marking_ci_wiring 10 passed; test_workflow_action_pins 8 passed; test_browser_resolver 5 passed; (+ installers, below).
## TEXT-1 (OPERATOR'S WORDS TO CHANGE): lodestar/README.md Print bullet. Old: "Printing clears any text you have selected on the page, so the print box does not offer
"Selection only" (that option printed a sheet without the marking)." New: "Just before it prints, the page clears any text you have selected, so the print box does not offer
"Selection only" (that option printed a sheet without the marking); text selected inside a slide-title box can still be selected after the print, and the box is not offered then either."
Why: P-V1 D8 real dialog after.sel 12 (title-box selection survives, box not offered). My CI-shaped probe (probe_sel.py: dispatch beforeprint/afterprint) shows the box's selection
collapsed [0,19]->[0,0] and NOT restored: so I deliberately word the after-print state as "can still be selected" (true in P-V1's real-dialog measurement; the synthetic route is silent about it).
UNVERIFIED by me: the real dialog re-measure (P-RV1's job). Pins: grep tests/ tools/ docs/adr for "Printing clears" / "clears any text" / "selected on the page" -> none on README; no pin moved.
## TEXT-2: lodestar_launch.py module docstring now says "...loads nothing of Polaris²'s here but ONE file, /static/printguard.js (lane P, R-100 Q3: ...served unchanged)". Docstring only, no code. SHIPS in the archive
and the wheel/installers: REBUILD NEEDED at carry-in (LODESTAR.pyz, wheel + nine installers; test_installers lockstep red "embedded wheel is STALE" already red from P-B's src changes).
## TEXT-3: test_lodestar_server.py comment (:463) and test_lodestar_launch.py module docstring (:11) made true (comment/docstring only, no assert touched; old words quoted in the new text, R-173 named).
## statics on T after all edits: ruff check "All checks passed!"; ruff format --check "2505 files already formatted"; mypy src/ "Success: no issues found in 195 source files"; bandit -q -r src exit 0.
## v3 §7 mutants re-run in copies (c/<m>, both lane P modules = 83 tests, res-<m>-v3.log) — ALL RED, none survived:
m7in 11 failed (test_the_deck_prints_k_marked_sheets_in_every_view x4, ...old_7_3_in_sheet... twin); mInk 11 failed (k_marked_sheets x4, every_strip_is_legible x2, twin);
mInkZone 4 failed (every_strip_is_legible x2, one_slide_prints_one_marked_sheet..., twin); mPG 22 failed (nothing_to_print x6, k_marked_sheets x4); mHide 18 failed
(cannot_mark_every_sheet x6, ...); mVis 43 failed; mEmpty 10 failed (nothing_to_print x6, legible x4); mMark 1 failed (test_the_guard_follows_the_pages_own_marking_switch);
mGuardInk 53 failed; mSel 5 failed (selection_is_cleared x4 + twin); mSelAsync 5 failed (same); mIdHide 4 failed (id_boosted_hide_copy_still_holds, layered_hide_alone x2, twin);
mLayerHide 10 failed (layered_hide_alone x2, hide_copy_removed twin, ...). (mutators: scratch/P-FIX1/mutate.py, rebuilt: P-V1's were gone.)
## GATE on T (one file per run, scratch/P-FIX1/gate/*.log) + done
print_guard_browser 65 passed (41+24); print_sheets_browser 18 passed; test_lodestar_launch 5 passed; test_lodestar_server 197 passed; page_hygiene 13 passed; launch_browser 14 passed;
test_state_docs 5 passed; test_lodestar_pyz 4 failed 32 passed = the 4 lockstep reds, REBUILD NEEDED (committed_pyz_byte_identical, members_exactly_the_allowlist, exactly_60_members, static_members_are_exactly_what_the_server_serves);
on a COPY with the archive rebuilt (build_lodestar.py: "1,961,530 bytes, 60 members"): 36 passed. test_installers: 1 failed (embedded wheel STALE: P-B's src + TEXT-2 docstring) = REBUILD NEEDED (wheel + installers), 74 passed.
Diff vs f197e16+P-B.patch (git apply on a clean archive): P-FIX1 changed ONLY: ci.yml, lodestar/README.md, web/lodestar_launch.py (docstring), tests/lodestar/test_lodestar_launch.py (docstring), test_lodestar_server.py (comment),
test_lodestar_print_guard_browser.py (additions + W7 docstring bullet). Lines removed from existing tests: docstring/comment lines only; NO assert deleted/changed. No src code line, CSS or JS changed (STOP rule not triggered).
