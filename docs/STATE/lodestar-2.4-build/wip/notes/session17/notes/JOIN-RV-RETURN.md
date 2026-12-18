# JOIN-RV RETURN — PASS (Opus 5.5), 23:42Z. Re-verify of R-151 candidate A in T = $B/wt/JOIN (edited nothing).
DIFF: only base.css (+5/-1): rule B's ink (#000 on #fff, border 0, box-shadow none, !important, text unchanged) moved into ONE rule
`body>.cui-banner,.cui-banner.op-print-mark{…}`; position/font/padding stay on `body>.cui-banner`. Nothing beyond R-149/R-151; every R-104 twin anchor still counts 1.
DECK FILE WHOLE (Chromium 158): T "63 passed". MUTANT m1 (strip selector dropped, my copy): "24 failed", all at :580, the SAME 24 names as FIX2's red-on-T — RED BY NAME.
m2 (whole ink rule removed): marking module 2 red, both m2's own (white-ink twin's anchor; its error leaks into the next test — FIX2's "load timeout" reading was a slip, testimony only).
PRINT MODULES WHOLE: cui_marking "89 passed", print_guard "122 passed"; noprint 1, ci_wiring 10, precommit 179, pyz 36 + build --check "current" -> NO REBUILD; ruff / format clean.
SCREEN (my probe: every element's full computed style + box, 3 pages x 4 themes x 4 states, base vs T): screen 0 CSS-caused differences (only self-animating nudge / jarvis scan, live sysmon bars, a lazy tooltip — shown by a control); print: ONLY the 40 deck strips change (theme ink -> black on white; the bottom strip loses a 1 px border).
REAL DIALOG (FIX2's driver copied + Letter/scale args; MY reader; tickets read back): base and m1 print strips on purple (80,43,133)/(58,22,96); T 19 runs — 4 themes x Background graphics OFF and ON, None/Default/Minimum, A4 + LETTER, Scale 75/150 %, K2 + K3, CUI + UNCLASSIFIED: 84 of 84 strips black on white. Looked at sheet 1.
NOTES: no positive test pins black-on-white (pre-existing, main too); bottom strip 1 px shorter in print.
UNVERIFIED: CfT 160; non-Chromium print; real printer. Notes: $B/notes/JOIN-RV.md
