# JOIN-FIX2 RETURN — DONE (Opus 5.5), 22:35Z. R-151 candidate A built in T = $B/wt/JOIN.
CHANGE (base.css only, +5/-1): rule B split — position/font/padding stay on `body>.cui-banner`; the ink (color #000 / background #fff /
border 0 / box-shadow none, all !important, text unchanged) moved into ONE rule `body>.cui-banner,.cui-banner.op-print-mark{…}` with a comment.
Every R-104 twin anchor still occurs once. No app.css edit, no test edited, no pin moved. LODESTAR loads no base.css: test_lodestar_pyz 36 passed -> NO REBUILD.
RED/GREEN (Chromium 158): deck file on T before "24 failed, 39 passed" (all :580); after "63 passed".
MUTANTS (copies): m1 `.op-print-mark` dropped -> deck "24 failed", the SAME 24 names, RED BY NAME. m2 whole new rule removed -> deck 63 passed (it
only compares strips to bars); the marking module: `test_mutation_white_ink_goes_red_by_name` red (anchor count 0). NOTE: no positive test reads the
bars' print ink (pre-existing, main too).
REAL DIALOG (driver RE-CREATED: full CfT 158 headed under xvfb-run, the preview's own model set, ticket read back, its Save button; my pixel reader):
T, 10 runs, 4 themes, bg OFF and ON, None / Default / Minimum, timeline K2 + compare K3: 44 of 44 strips black (0,0,0) on white (255,255,255).
m1: white on purple (80,43,133) / jarvis (58,22,96): NOT. Looked at sheet 1 of each.
SCREEN: computed styles of every .cui-banner, 4 themes, 2 pages, rest / built / after: identical before and after; print: only the strips change.
GATE: deck 63, cui_marking 89, print_guard 122, print_noprint 1, ci_wiring 10, 10 lodestar browser files green, precommit 179, the 24 other
base.css readers green (r10 [jarvis] = the named env red); ruff, format, mypy, bandit clean.
UNVERIFIED: CI's CfT 160; Letter/scale in the dialog. Notes: $B/notes/JOIN-FIX2.md
