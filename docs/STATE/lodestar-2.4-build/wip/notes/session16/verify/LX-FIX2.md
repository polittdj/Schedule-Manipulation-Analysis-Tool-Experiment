# LX-FIX2 notes (fixer after verifier 2, lane LX, lead A182) — started 2026-12-11 00:55Z
T = build/wt/LX (detached 2c32671f, lane STAGED: 11 files). Scratch: build/scratch/LX-FIX2/.
Read WHOLE: _COMMON-S16, STAGE-RULES, LEAD-RULINGS-A181 (R-74..R-100), LEAD-RULINGS-A182 (R-101..R-108), lanes/LX.md (+R-92, R-97, R-108),
LX-B md/RETURN, LX-V1 md/json/RETURN, LX-FIX1 md/RETURN, LX-RV1 md/RETURN, LX-V2 md/json/RETURN.
OWN (R-108): T-W1, T-X1, X3 — tests and test comments ONLY. NOT X2 (toast, lane S) and NOT J1 (join step).
## in progress: read the two test modules; QC-3
## QC-3 (attacked on T before/at the first edit) — 01:02Z
- import trap: PYTHONPATH=T/src:T/tests -> .../wt/LX/src/schedule_forensics/__init__.py (printed).
- A1 W1a / W1b survive the lane's 3 files: REPRODUCED in my copy scratch/LX-FIX2/mut (== T; LX-V2's mutants.py, paths re-aimed):
  W1a SURVIVED, W1b SURVIVED (test_workbook_marking 10, per_request 2, test_exports 17). HOLDS.
- A2 the route table can name the routes: routes_probe.py on T: 43 /export/ paths; 41 whose endpoint closes over
  _export_response (co_freevars); the same 41 = /export/ paths without "pptx"; no route outside /export/ closes over it. HOLDS.
- A3 every route answers 200 with LX-V2's query params once the golden pair + a list + a compare pair + one question are
  loaded: HOLDS (the test is green on T, 41 routes x 3 steps). A4 run time: 22 s for the new test. HOLDS.
## T-W1 — DONE: tests/web/test_workbook_marking_per_request.py::test_every_workbook_route_follows_post_settings (+ docstring para)
- routes from app.routes (closure over _export_response) cross-checked against /export/ non-pptx paths; floor 41.
- steps: launch CUI -> POST /settings UNCLASSIFIED -> CLASSIFIED; every route, every sheet's (oddHeader, oddFooter) == typed words.
- GREEN on T: 3 passed (24 s). RED on pristine 2c32671f src (scratch/LX-FIX2/pre + T's tests): 3 failed (new test: UNCLASSIFIED step,
  ADR-0113 words on every route). Mutants (copy, restored after; diff -rq src == T): W1a RED by name, W1b RED by name (assertion shows
  'Unclassified' at the launch/CUI step on risk-register-template, ask, ...), W1c (mine: ONLY the trend route under-marks) RED,
  B-V7 / B-V11 RED in all 3 tests of the module.
## in progress: T-X1 (text pins), X3 (test comments)
## T-X1 — DONE (01:04Z): tests/reports/test_workbook_marking.py: test_the_shipped_sentences_say_the_workbook_follows_the_marking
  + test_mutation_the_old_sentences_are_named (+ a docstring paragraph). Typed oracles: the tour's marking step (served via
  studio_config), lodestar/README.md's sentence, README.md's Word and Excel sentences — compared after flattening ** and line breaks;
  _FALSE regex (Excel ... always keep(s) / fixed CUI) over the same three texts.
- REPRODUCED first: RV1's X1-revert re-created from its description (scratch/LX-FIX2/xrevert.py: tour + lodestar/README, plus README.md
  back to the pre-lane paragraph) in the copy: test_workbook_marking 10 passed, test_lodestar_frame_browser 49 passed (run/x1-revert-pre.log).
- GREEN on T: 12 passed. RED by name (test_the_shipped_sentences_say_the_workbook_follows_the_marking) on EACH revert alone: tour,
  lodestar/README.md, README.md (1 failed / 11 passed each); and on "true sentence kept + 'The Excel downloads always keep the CUI
  marking.' appended" (the _FALSE half: 'Excel downloads always keep'). Copy restored after each (diff -rq clean).
## X3 — DONE: tests/lodestar/test_lodestar_frame_browser.py: the comment above _OVERCLAIM and the docstring of
  test_no_lodestar_copy_says_the_marking_reaches_every_export rewritten true (no assert, no regex, no code touched).
  NOTE for the lead: the rule's FIRST reason (a fixed CUI Excel header) is gone; the assert is kept (anti-weakening) with the reason
  that remains (the copy names what the switch reaches). Whether "every export" should now be allowed is the lead's, not mine.
## NOT DONE by ruling (R-108): X2 (the toast, lane S's file), J1 (the join test, carry-in step).
## statics on T: ruff check . All checks passed (rc 0, after shortening one comment line I wrote); ruff format --check . 2289 already
  formatted; mypy src/ Success 195; bandit rc 0. No src touched by me.
## in progress: gate.sh (9 files one per run, background) -> scratch/LX-FIX2/run/gate-results.txt
## GATE DONE (01:06Z, scratch/LX-FIX2/run/gate-results.txt): workbook_marking 12 · per_request 3 · frame_browser 49 · test_exports 17 ·
  record_2_2 22 · onepager_deck_exports 30 · export_endpoints 7 · test_app 32 — all passed; test_lodestar_pyz 2 failed / 34 passed = the
  EXPECTED lockstep reds (lane's earlier src edits; I touched no archive member): REBUILD NEEDED (unchanged by me).
- anti-weakening: in the three files I touched, NO line of code or assert removed or changed (git diff: frame_browser = comment + docstring
  lines only; the two lane modules: additions only). pins_moved: none. 3.10 probe: not needed (no src / archive member touched).
## STATUS: DONE — return written.
