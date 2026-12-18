# HOT-V1 RETURN — first verifier (Fable), POLARIS print hotfix, 2026-12-11 07:21Z
STATUS: FINDINGS — 1 PRODUCT (LAW 1), 3 TEETH (one on LAW 1), 2 TEXT.
HOLDS (real dialog, full Chromium 158 under xvfb; my own reader): on T every sheet marked whole at Default / None / Minimum hf off+on / Custom 4 x Letter / A4 / A5 / Legal, landscape, Size 90 / 175 %, dialog Scale 50-200 %, CUI and UNCLASSIFIED; every page at None (43 runs); 0 words of main's Default print lost (12 pages). RED on main the same way. Guard: 15 runs, one sheet, notice uncovered. The design's ten twins red BY NAME; 30 of 30 witnesses red on main. Diff = the ruled patch, inside @media print; no assert moved; screen: no computed property differs (37 cases). Trial merge into #738 (4017fda6): clean, deck + LODESTAR pixel-equal, both modules green.
P1 PRODUCT: a chart in FULLSCREEN (⤢, top layer) printed at None: `T-fs-analysis-None n 12 nt 1..12 nb 1..12` (Ctrl+P too); Minimum-hf-on: top missing; Default fine. Main the same; R-104 line 1 unmet.
T1: print-marking out of `check.needs` / one module / no skip-fail: all tests green. T2: bars' z-index dropped: both modules pass whole; a `.cf-max` chart then prints unmarked. T3: padding-bottom 5vw survives.
RULE Z: marking holds on 36 pages. Z1: /standards at Size 90 % loses 10 rows' column main printed (dialog Scale 90 restores). Z2: timeline ticks follow the screen's Size. X1: comment / Q9's reason overstate. X2: EDGE_PAGES floors unused.
GATE: statics clean; 42 files green but the wheel lockstep (close-out) and r10[jarvis] (env).
UNVERIFIED: the CI job on a runner; a skipped `check` under branch protection; P1 under a window manager; other browsers; printers.
LEAD RULING NEEDED: P1 fix or disclose; pins for T1-T3; Q9's wording.
