# P-FIX4 notes (Sonnet) 2026-12-17, tree T=$B/wt/PB
- 20:51Z brief read. Count run #1 (4 modules, pre-edit module) started: scratch/P-FIX4/count4.log.
- 20:55Z NOTE: I appended TEETH-2 tests to the guard module while count run #1 was running (collection had already
  happened); the final count is re-measured AFTER all edits, run #1 is only the old-count reference.
- 21:00Z count run #1 (4 modules, pre-edit): 387 passed in 522.98s (log scratch/P-FIX4/count4.log).
- TEXT-1, TEXT-2, TEXT-B edited (guard module POSITIONING comment; test_lodestar_pyz.py MEMBERS comment).
- TEETH-2: appended to the guard module: screen_faults/_screen_case + test_on_the_screen_the_guard_is_never_shown_and_the_app_stays_usable
  (2 pages x chromium/not-chromium/scripting-off = 6) + 2 mutation twins x2 pages (4) = 10 new tests. green on T (10 passed).
  RED BY NAME on copies of T (P-V2's job.sh, mutator g9b_media_all / g1_guard_on_screen, twins deselected): logs
  scratch/P-V2/mlogs/g9b_media_all.f4b.log (5 of 6 red: every non-lifted case + chromium-launch; chromium-deck passes = expected, lifted
  page: print rules not applied... see note) and g1_guard_on_screen.f4b.log (6 of 6 red). Reds are fault-list asserts, not Timeouts.
- TEETH-CI: wiring guard MODULES -> 4, MIN_PASSED 211 -> 397 (387 measured + 10 new TEETH-2 tests; to be CONFIRMED by the final 4-module run).
  RED (new guard vs old ci.yml, scratch/P-FIX4/wiring-red.log): test_the_print_job_runs_both_print_modules_and_only_them + test_the_print_job_fails_unless_enough_tests_passed.
  ci.yml: print-marking pytest line names the 4 modules; floor 397 in code + error text; header comment; a JDK chmod step (same as `browser`'s)
  because the sheets module's twin is Java-gated and the tool refuses a world-writable JDK (UNVERIFIED on the real runner).
  GREEN after: wiring 10 + action pins + parity ledger + browser resolver + audit => 33 passed, 9 xfailed.
- NOTE (not edited): docs/adr/0568 text still says 211 (historic ADR; lead).
- 21:11Z final 4-module run: 397 passed (530s) == floor 397 in ci.yml + MIN_PASSED. (count4b.log)
- 21:19Z owed jobs2 reruns (P-V2 job.sh, copies; logs scratch/P-V2/mlogs/*.f4u.log / *.f4nl.log), unpatched witness set + new tests deselected:
  RED BY NAME (behaviour: "the sheet reads ''"/"prints 14 sheets"): g6c vPos 21 failed (test_a_page_print_rule_cannot_move_the_guard_off_the_sheet),
  g6d vForcePlain 21 failed (same), g5b hide-id (no-layer) 1 failed (test_without_the_layer_the_id_boosted_hide_copy_still_holds),
  g6e vForceId (no-layer) 4 failed (test_without_the_layer_the_forced_guard_still_holds + 3 children), g8d id child copy (no-layer) 3 failed
  (test_without_the_layer_the_guards_children_still_hold[*-classes-out-rank-the-child-force]).
  EQUIVALENT, ran 0 reds: g6b plain force without visibility (105 tests green: the children's own visibility force `...ls-print-guard *{visibility:visible!important}`
  shows them, P-V2 probe p3), g6a plain force without display and g8b child plain without display (25 no-layer witnesses green: the id-boosted copy
  (1,x,x) carries the same display!important in the same unlayered cascade over the very same elements, since no element has id ls-print-guard, so
  any rule that beats it beats plain too).
- Final: ruff check/format clean on the 3 files; formatted guard module re-run 41 green + wiring 10 green. Count stays 397 (no test added after the 397 run; only formatting/comment).
