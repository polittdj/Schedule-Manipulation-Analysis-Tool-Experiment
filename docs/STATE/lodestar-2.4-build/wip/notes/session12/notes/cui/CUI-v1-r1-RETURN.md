# CUI-v1-r1 RETURN - PASS (no PRODUCT / TEETH / TEXT defect)
W = build/wt/cui @ a31525e3 + uncommitted. W NOT edited. Own probes: build/scratch/CUI-v1-r1/ (p.py, scr.py, redcopy/).
## Diff: src = base.css only (+35 vs c04193ae; one comment + one @media print block, 4 rules + scanline rule) and pyproject 1.0.317.
Other changed files (ADR-0565, HANDOFF, NSP, SESSION-LOG, the module, nine installers) all belong to R-56. Read every changed line.
## LAW 1 - own per-sheet check (pdftotext -layout: first and last non-empty line of EVERY sheet == the DOM bar text; -bbox: nothing but the marking line in the top/bottom 36 pt)
- 26 GET pages (/help /risks /integrity /driving-path /path /portfolio /resources /volatility /ribbon /workbench /compare /trend /scurve /forecast
  /margin /cei /curves /groups /settings /brief /evolution /launch /onepager-compare /onepager /analysis/TP1.. /analysis/TP4_v5) x Letter, A4, Legal,
  console, session of 7 schedules (TP1, TP2, TP3, TP4 v1/v2/v4/v5 - not the builder's or CUI-v1's population): 78 prints, 270 sheets, 0 sheet
  unmarked top or bottom, 0 intrusion. c04193ae on the same: [1,0..,0] on every multi-sheet page (the defect reproduced).
- 4 pages (/risks /forecast /analysis/TP1 /onepager-compare) x daylight/apollo/jarvis x 3 papers: 36 prints, all sheets marked.
- UNCLASSIFIED (console+jarvis, 3 pages, 3 papers): 18 prints all marked; the bar text is the UNCLASSIFIED one.
- Spanish (language=es, console+apollo, 3 pages, 3 papers): 18 prints all marked; bar text is data-no-i18n English, band == bar.
- CI font set (fonts-ci3.conf): /help Letter 22 sheets, all 22 marked top+bottom.
- All 111 GET routes (+ 404s) that return HTML carry two .cui-banner bars (so every page selects a named page).
- Nothing hidden: old vs new per-sheet content-word multiset identical on /help, /risks x daylight/jarvis (HUD % masked); sheet counts equal;
  marking at y 11.8-25.4 pt, first content word at y >= 38.1 pt (12.7 pt clear).
- jarvis: raster ink share /help sheet 3 (40 dpi): c04193ae 0.0003 (BLANK), W 0.0309, daylight 0.0281 - the scanline rule restores the content.
## Screen unchanged (own diff, two loads, c04193ae base.css served by page.route vs W's; every element + html/body/.cui-banner ::before/::after,
all computed props + box, screen media; sysmon HUD masked; box-shadow pulse and jarvis scanline background-position animation masked as noise)
- /help, /onepager x console/daylight/apollo/jarvis: 0 diffs. /analysis/TP1: 0 diffs console+daylight; apollo/jarvis show index/count noise (3100 vs 3098
  elements = a lazily built panel, differs run to run; same pages 0 diffs in other runs) - not CSS.
- Teeth: W's block served as @media all -> 12-14 diffs by element (.cui-banner, ::before/::after; jarvis also BODY::after).
- (the brief's /activities is not a route; /analysis/{name} is the activity table.)
## New test
- W default fonts: 25 passed (79 s). W under fonts-ci3.conf: 25 passed (73 s).
- Scratch copy with c04193ae's base.css (byte-identical, cmp): 25 failed + 1 error, by name ("sheet 1 of 21: no marking at the top", "the rule block is not ONE rule").
- Own mutants (scratch copy of W): (C) @page cui @bottom-center text one letter short -> 11 red by name ("the bottom margin holds ['CONTROLLEDUNCLASSIFIEDINFORMATION•CU']");
  (E) scanline rule on body::before instead of ::after -> 4 red by name ("sheet 1 of 21: shows 69 of 250 runs" ... all sheets).
## Gate
ruff check 0 | ruff format --check 0 (1483) | bandit exit 0 | node --check all clean | mypy n/a (no .py under src changed).
airgap + csp_strict_scripts + egress + state_docs + standing_rules + tests/installer (lockstep, byte-exact static): 122 passed.
28 other modules that read base.css: 578 passed, 3 skipped, 9 xfailed, 1 deselected.
## RECORD (not a defect of this change)
tests/web/test_r10_performance_contract.py::test_panelkit_click_drives_a_performance_tile[jarvis] FAILS on this machine (button heights [20,19], SCREEN, font
fallback): fails identically with c04193ae's base.css (scratch copy) - pre-existing, environment. CI is the arbiter.
Text re-read: ADR-0565 / HANDOFF / NSP / SESSION-LOG say 25 tests, 25 failed + 1 error, 21 or 22 sheets, ADR-0564 = #755, LIMIT (Chromium) stated, jarvis in
Decision 4; no stale "21 tests" left. ADR's "style-src ... unsafe-inline" sentence is TRUE (security.py:29).
UNVERIFIED (unchanged): Firefox/Safari print; the real dialog's "Margins: None"; backgrounds-on gradient overlay by raster only in the earlier notes.
lead_ruling_needed: none.
