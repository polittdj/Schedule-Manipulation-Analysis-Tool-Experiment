# HOT-FIX1 RETURN — fixer after verifier 1, POLARIS print hotfix (lead A182, R-119). 2026-12-11 08:22Z
STATUS: FIXED (P1, T1, T2, T3, X1, X2). Notes: notes/HOT-FIX1.md.
P1, measured in the real dialog first. a (bars cloned into the fullscreen element): marked, but every sheet prints the CHART. b (exit fullscreen on beforeprint): marked, the page at rest WITH the chart, but it is a RACE: through page.pdf the exit lands after afterprint, so every sheet is unmarked. c (`:not(:root):fullscreen{display:none!important}`): marked on every path, but the chart is missing.
CHOSEN: c + b. Rule F in base.css is the LAW 1 guarantee. The exit in chartframe.js gives the chart back wherever it wins (the dialog: window.print() and Ctrl+P). printguard.js is untouched.
Fixed tree, real dialog: 9 of 9 runs marked: None, Min+hf, Default, Ctrl+P None/Default, jarvis+bg, Custom4 A4 landscape, at rest, /help. UNCLASSIFIED marked. The guarded print with a chart in fullscreen is the same as at rest.
WITNESSES (red first): P1 [bg-off, bg-on] red on T. mFs is red by name. The exit witness and mExit stand beside them. T2: the .cf-max witness and vZidx. T3: vRbot. T1: new tests/guards/test_print_marking_ci_wiring.py, red by name on ciNeeds / ciOneModule / ciNoSkipFail plus 5 more.
READER: _edge_faults gains a PAINTED-OVER check, and under now also counts a line whose glyph box reaches into the bar's own ground. If either is switched off, its twins go red.
PINS MOVED: W1 at_least 2 -> EDGE_PAGES[path] (X2; floor 99: red only after). Under-check is a superset. No assert removed.
X1: base.css rule Z comment + W10 docstring corrected. Q9 / ADR-0568 are the lead's.
GATE: 53 files, all green but r10[jarvis] (env-only). ruff, format, mypy, bandit clean. node --check ok. NO REBUILD (not archive members).
NOTE: T2's witness excludes `under` (HOT-V1 N5, unruled).
UNVERIFIED: CI runner; other Chromium/browsers; printer; trial merge into #738 not re-run; b's race on slower machines.
