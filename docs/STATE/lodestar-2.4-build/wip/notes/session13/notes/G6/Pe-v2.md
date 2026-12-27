# Pe-v2 notes (started Wed Dec  9 02:19:48 UTC 2026)
- 02:20Z wt/Pe HEAD == H6 2668bf89 OK; status: only 3 untracked owned test files; diff --stat H6 empty.
- read whole: _COMMON-R5, A176/A177/A178/A179 rulings (R-58, R-66), brief, 17 amendments, atk RETURN, STAGE-E-G5, all Pe/Pe-v1*/Pe-fix* notes (testimony).
- md5 of the three files at start below.
ad4a47fc338d62c52cdd545efbeb2798  tests/lodestar/test_lodestar_deck_page.py
434665155b1e394c4f58d89b08b7449e  tests/reports/test_onepager_deck_render.py
352d97389418c4eb942c1c35805276e6  tests/web/test_onepager_deck_render.py
/tmp/claude-0/s/307120090921/scratchpad/build/wt/Pe/src/schedule_forensics/__init__.py
- 02:21Z reports file '10 passed in 19.76s'; lodestar file '3 passed in 6.35s'; web default fonts started bg (out/web-default.out)
- 02:23Z web module default fonts '14 passed in 133.19s'. Wrote probes/oracle.py (own oracle).
- 02:25Z ORACLE (probes/oracle.py; out/oracle.out): 8 sessions (timeline/compare x K2 (continued Alpha, cross-slide link)/K1 x CUI/UNCL), marks in FILE+lane+task, sentinel in Owner, clock 2028-06-01, both programs: screens per page, print sheets DOM + page.pdf Letter/A4 + pdftotext, pptx (both), pdf (LODESTAR) by pdftotext, xlsx/pptx/pdf byte sentinel regex -> 'CHECKS ok 1200 FAULTS 0'. PRODUCT CLEAN. (2 instrument fixes first: pdftotext upper-case strips -> casefold; LODESTAR K=1 prints .ls-print-zone not #lsPrintPages.)
- 02:26Z oracle TEETH: T1 (server.py:921 marking(False)) -> 14 FAIL (LODESTAR pptx/pdf uncl, all K); T23 (paintMarks const CUI + lss-lane-name drops ' (continued)') -> 38 FAIL incl K=1 uncl sheet + p2 lane lines. Oracle can fail.
- 02:28Z K1Z mutant (studio K=1 print branch writes the CUI sentence into the zone's two strips) made in mut/K1Z
- K1Z: oracle red by name (timeline/compare-K1-uncl-LODESTAR sheet 1 marks CUI; paper Letter/A4 marking x0 + OTHER marking), K2-uncl clean (K=1-only mutant).
  K1Z vs Pe web module -k "paint_every_page_of_one or unclassified or no_slide": "5 passed, 9 deselected in 20.61s" (SURVIVES);
  K1Z vs studio_browser -k print: "4 passed, 76 deselected in 5.56s" (SURVIVES; its K=1 print pin is CUI-only).
  K1Z vs lodestar deck_browser + progress_page: running bg (out/K1Z-lodestar.out).
  grep: no test reads .ls-print-mark / .ls-print-zone in an UNCLASSIFIED session except Pe's web module (K>=2) and studio_browser (screen banners only).
- QC-2 checks: cc.LANE = ext:Text1, cc.FLAG = ext:Flag1, PAIR_CLOCK 2026-09-01 (B's comment TRUE). POLARIS² print strips: one code path at every K (onepager_links.js sheets(): (P || [o.first]) — strips cloned from the banners), so no K-specific seam there.
- 02:31Z K1Z vs lodestar deck_browser + progress_page: '96 passed in 145.05s' (SURVIVES).
- 02:32Z K1Z vs test_lodestar_studio_browser.py WHOLE: '80 passed in 66.32s' (SURVIVES).
- 02:33Z grep: of the LODESTAR files that print, none but Pe's web module and studio_browser (screen banners) holds an UNCLASSIFIED session -> K1Z survives the suite. CI-fonts run of web module started.
- 02:35Z web module CI fonts (fonts-ci3.conf): '14 passed in 136.99s'.
- 02:38Z GATE: ruff 'All checks passed!'; format '2157 files already formatted'; bandit exit 0; browser_resolver '5 passed'; census 76 modules, of Pe's 3 only tests/web/test_onepager_deck_render.py; 0 chromium/playwright/.launch( text in the other two; collect-only of the 3 files together '27 tests collected'.
- must-hold: record_2_2 22; deck_exports 30; deck_studio 13; restore_api 15; web deck_page 19. Running bg: lodestar_server, lodestar deck_browser, web deck_browser, build --check, py310 (out/musthold2.out).
- R-58 items: 1 no xfail (grep 0), R-56/#756/ADR-0565 named in web docstring; 2 C3 'no data word' only; 3 lead's; 4 no real file in tests (grep 0); 5 C4 inside budget; 6 both font sets green (14/14 each); 7 A3/C2 regression guards.
- DEFECT candidate (TEETH, LAW 1 guard survivor, NEW kind -> lead): K1Z (studio K=1 print) survives every file that prints the studio.
- TEXT backlog: reports module docstring para 1 says LODESTAR's list is 'uploaded the way a browser uploads it' — true of A1 only (A2 loads by the action, A3 sets state attributes); B docstring names '/onepager/clear' for both pages (compare uses /onepager-compare/clear).
- 02:42Z lodestar_server 197; lodestar deck_browser 13; web deck_browser 58; build --check current exit 0; py310 11 passed. End: HEAD H6, status only 3 untracked, md5 unchanged, no process alive.
