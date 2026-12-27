# P-RV4 RETURN — lane P loop 4 RE-VERIFIER (Opus 5.5 high), session 19, 2026-12-17 (21:41Z-21:59Z). Notes: notes/P-RV4.md. Scratch: scratch/P-RV4/. Nothing tracked edited, nothing committed or pushed.
STATUS: FINDINGS (one TEXT, NOTES). No PRODUCT, no TEETH. lead_ruling_needed: none.

(1) THE DIFF. Baseline = f197e16 + session19/wip/PB-build-on-f197e16.patch. It is cmp-equal to P-RV3's c/T on every changed file. Loop 4 changed 4
files: ci.yml, tests/guards/test_print_marking_ci_wiring.py, tests/lodestar/test_lodestar_pyz.py (comment only) and the guard module (+111/-4).
No src, CSS or JS line changed, so mypy and bandit were not re-run and loop 4 needs no LODESTAR.pyz rebuild. REBUILD NEEDED still stands at
carry-in for lane P's CSS. ruff check "All checks passed!" and format "2505 files already formatted" on T. ci.yml parses as YAML.
Anti-weakening holds: every removed line is a comment or docstring line, except the pytest line (replaced by a superset) and the floor
(raised 211 -> 397). The old MIN_PASSED value is kept in a comment. No assert was deleted or loosened.

(2) THE FLOOR EQUALS THE REAL COUNT. I pulled the print-marking step out of ci.yml verbatim and ran it under bash -e -o pipefail on a copy
of T: "397 passed in 523.65s", STEP EXIT 0, no SKIPPED. Per module (--co): 89 + 122 + 18 + 168 = 397. The step's own checks on that real
print.txt: floor 397 exits 0, floor 398 exits 1. So the floor is the exact count.

(3) WITNESSES RED -> GREEN.
- TEETH-CI: the wiring guard is GREEN on T (10 passed). Against the old ci.yml it is RED by name: test_the_print_job_runs_both_print_modules_
  and_only_them and test_the_print_job_fails_unless_enough_tests_passed.
  My own ci.yml mutants, all red by name: floor 396 / 211 / 398 -> fails_unless_enough; guard module dropped, sheets module dropped, a -k
  narrowing, a module named twice -> runs_both.
- TEETH-2: the screen witness is green on T (6). I wrote my own CSS mutants and ran them against the witness alone (twins deselected).
  Every one went red BY NAME as a fault list, with 0 timeouts:
  - @media screen,print and @media all: 5 red (chromium-deck passes, as expected: the deck has a print zone);
  - the guard's screen rule changed to visibility:hidden, or dropped: 6 red each;
  - the hide rule leaked to the screen: 4 red;
  - the lifted .ls-root hide leaked to the screen: 1 red (chromium-launch);
  - the force rule leaked: 4 red;
  - .ls-root visibility leaked: 4 red;
  - pointer-events:none, or a full-screen overlay: 4 red each ("a click ... does not reach it").
  Test-file mutants: screen_faults returning [] reds all 4 twins; the app-hidden clause switched off reds the g9b twins; the guard clause
  switched off reds the g1 twins.
- The ci.yml readers on T: 33 passed, 9 xfailed. test_installers: 1 failed, the lockstep test (REBUILD NEEDED, expected).

(4) TEXT-1 / TEXT-B / TEXT-2 are TRUE, measured with a probe on a copy.
- Guard mode: visibility:hidden on the guard element alone, at (1,2,2) or (0,3,2), is HELD. On the children it is held at (0,2,1) and
  blanks the sheet at the (0,2,2) tie and at (0,3,1).
- Lifted (launch and empty): display, visibility and position rules at five classes (0,5,1) are HELD; at six classes (0,6,1) they blank
  the sheet. A children-display rule at the (0,6,2) tie blanks it.
- MEMBERS has 60 entries. printguard.js is the only POLARIS static file in it, and it is unchanged since ad6bfebe.

(5) THE OWED RERUNS. I read P-FIX4's logs. vPos and vForcePlain: 21 red each ("the sheet reads ''"). g5b: 1 red ("prints 14 sheets").
vForceId: 4 red. The id child copy: 3 red. I accept the g6b, g6a and g8b equivalences: my probe confirms that the children's visibility
force shows them under a hidden guard element, and the id-boosted copy carries the same display at higher specificity.

FINDINGS
- TEXT-RV4-1: loop 4's own change made some "two" / "both" wording false.
  - ci.yml: the pipefail comment ("both modules skip without playwright") and the floor comment ("the tests the two modules hold
    (R-122)").
  - test_print_marking_ci_wiring.py: the module docstring (line 1 "runs both print modules"; lines 19-20 "runs ONLY the two modules
    ... both modules skip"), the line-46 comment ("the two modules it must run") and the docstring of test_the_print_job_runs_both_print_
    modules_and_only_them ("exactly the two print modules"). The test's NAME is kept on purpose (P-FIX4).
  - Also: the ci.yml header says "The first two modules are the witness: the paper itself read sheet by sheet", which suggests LODESTAR's
    two modules do not read paper. They do read it, with the same _Paper reader.
  These are words only: fix them in stage E, or with a Sonnet text fix.
- NOTE-RV4-1: the screen witness's "reached" and control-box clauses have no mutation twin. My r7 and r8 show those clauses bite, but if
  the clauses were weakened every test would still pass. The new twin anchors (GUARD_GATE, GUARD_HIDDEN_ON_SCREEN) each occur once in the
  CSS (measured), but no anchor-once pin holds them, unlike the force and child anchors.
- NOTE-RV4-2: the screen witness covers deck and launch. It does not cover the empty studio. The lifted rule that would hide the app on
  the empty studio is the same rule, and it is caught on /launch (r4).
- NOTE-RV4-3: docs/adr/0568 still says 211 (historic; the lead's ADR and handoff refresh should say 397). "LODESTAR's two (lane P,
  R-186)": the ruling was R-187.
- UNVERIFIED: the JDK chmod step and the 4-module job on a real GitHub runner, including whether lane P's modules flake inside `check`'s
  needs. The first CI run on #738 settles both. Real non-Chromium browsers are simulated (as before).
