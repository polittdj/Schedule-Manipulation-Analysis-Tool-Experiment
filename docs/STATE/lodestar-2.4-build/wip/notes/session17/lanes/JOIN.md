# LANE JOIN — the deck strips' print ink after main's hotfix (R-149; LAW 1). T = `$B/wt/JOIN` (detached at #738's head 019c7e4).
THE FIXER (JOIN-FIX, Opus high) OWNS in T: the print CSS of the deck strips (find by name: `op-print-mark`, `.cui-banner` rules in
`src/schedule_forensics/web/static/*.css`, and LODESTAR's own sheets if they carry the strips — `lodestar_tokens.css`,
lodestar studio CSS), nothing in base.css's rule B itself unless the ONE-SOURCE requirement needs a shared selector there (then
say so first: STOP). R-149: on paper every deck sheet's strips print black on white (the page banner's print ink), every theme
(console / daylight / apollo / jarvis), with or without Background graphics; the screen unchanged (measure computed styles
on screen before / after in all four themes). RED FIRST: the 32 CI failures of tests/web/test_onepager_deck_browser.py are red on
T here (run the file WHOLE, background, results on disk); green after with NO assert changed. A mutant (the new rule removed)
red BY NAME. Then run, one file per run: the whole deck file, tests/web/test_cui_marking_every_sheet_browser.py,
tests/web/test_print_guard_non_chromium_browser.py, every tests/lodestar/*browser* file, tests/web/test_print_noprint.py,
tests/guards/test_precommit_blocklist.py (the hook census reads comments: no signature literal in a CSS comment); ruff / format.
If any LODESTAR archive member changed, say REBUILD NEEDED. Plus ONE real-dialog print (full Chromium headed under xvfb-run, as
HOT-V1 did) of a deck page with Background graphics OFF: every sheet's strips read black on white.
THE RE-VERIFIER (JOIN-RV, Opus high; edits nothing): the diff only what R-149 orders; the mutant red by name; the deck file and
both print modules whole; the screen unchanged in four themes; the real dialog with Background graphics OFF and ON. PASS / REOPEN.

# R-151: BUILD CANDIDATE A (from `$B/scratch/JOIN-FIX/candidate-A.diff`, re-derived against T, not pasted blind). THE FIXER now
# (JOIN-FIX2) OWNS base.css's rule B (the split ONLY: the ink into one shared rule naming `.cui-banner.op-print-mark`; every other
# declaration of rule B unchanged) — no app.css edit. Then everything in lanes/JOIN.md's fixer paragraph from "RED FIRST" on,
# plus the hotfix's own LAW 1 twins (tests/web/test_cui_marking_every_sheet_browser.py WHOLE: mInk and every rule-B twin still red
# by name in copies) and tests/guards/test_print_marking_ci_wiring.py.
