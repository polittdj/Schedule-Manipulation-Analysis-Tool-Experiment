# P1-verify notes (independent verifier) — started 06:19Z
- scratch built/ = cp of wt/P1; pristine/ = git archive e5ebd71a. Import proven in both.
- 1 OWNERSHIP: status shows only owned files + LODESTAR.pyz (artifact). OK.
- 2 RED (pristine + builder's 4 test files copied): hygiene+census+schedule_tables -> "22 failed, 102 passed" (11 hygiene, 5 sentences, typed-census, 5 pins)
- 2 GREEN (built): same + tripwire -> "146 passed in 37.14s"
- 3 MUTANTS (probes/mutate.py, copies m/<name>; run probes/runm.sh = hygiene+schedule_words+schedule_tables), log probes/mut1.log:
  KILLED: V4 _compare_rows schedule branch off ([compare-data-caption]); V5 compare left-off title not re-titled ([left-off-title]);
  V6 frame translate attr off ([timeline],[compare],[refusal]); V7 launch meta off ([launch]); V8 lsTitle writingsuggestions off
  (boxes[excel],[schedule]); V9 lsPrint unmarked (five_script_only).
  SURVIVED (124 passed each): V1 _panel `said.schedule or said.mixed`; V2 compare empty-window window_head said dropped;
  V3 timeline empty-window window_head said dropped; V10 compare panel words from the TIMELINE doc not _pair_words.
  Visible difference shown by probes/survivors.py (PYTHONPATH=<copy>/src:<copy>/tests:<copy>/tests/lodestar):
  V10 A (timeline schedule + compare excel pair): built 'Data grid — the compared rows...' / mutant '...compared tasks...','Export the tables'
  V1 C (mixed pair): built rows / mutant tasks+tables
  V2 B (schedules, window 2030-01-01..02): compare built '...compared tasks of ▦ DATA and the Excel export' / mutant '...compared rows ... Excel list'
  V3 B: timeline built '▦ DATA and the Excel export:' / mutant '▦ DATA and the Excel list:'
- survivors also survive the must-hold non-browser set (with lodestar/ copied in; without it 8 README-reading surface_uid tests fail = copy env): surface_uid "26 passed" each; the other 7 files ran in the first pass.
- 5 GATE built: ruff "All checks passed!"; format "862 files already formatted"; mypy "Success: no issues found in 195 source files"; bandit exit 0;
  gate files (studio_api surface_uid matching_notice schedule_controls onepager_page compare_page change_log_complete) "161 passed in 23.22s";
  resolver+i18n in the wt (copy lacks .github) "22 passed in 2.50s".
- archive rebuilt in built/: "wrote lodestar/LODESTAR.pyz (1,691,562 bytes, 59 members)", byte-identical to wt's (cmp). pyz+py310 "2 failed, 44 passed" -> the 2 = copy lacks .githooks; with it copied "2 passed". So 46/46.
- 3.10.20 from archive: stopped_page / lodestar_page carry translate="no" + meta: True True; _layout_pick "Excel layout" True.
- browser hygiene file: pristine (test copied) "4 failed, 1 passed in 3.62s" (dead[timeline|compare], tables[timeline|compare]); built "5 passed in 7.62s"
- Law 1: every text/html reply in lodestar/server.py goes through _html(studio_page|launch) / lodestar_page / stopped_page (grep _HTML: lines 319 303-empty, 328, 479) -> all three writers carry the opt-outs; hygiene test covers 5 pages. P1 adds no response, export, log label or toast.
- renders (2, looked at 2): shots/cmp_sched_{off,on}.png (probes/render.py). OFF: drawer shown, scrollWidth 1440, slack cols past box edge in its own scroll, caption "COMPARED ROWS — … HAD IN TH" cut (nowrap), no toolbar/Dismiss, "Excel layout". ON: drawer opened by [data-ls-data], palette/toolbar visible.
- NOT RUN: tests/lodestar/test_lodestar_studio_browser.py, test_lodestar_frame_browser.py (builder testimony: 55 / 54 passed); browser files under the 4 survivors.
## VERDICT: PASS-WITH-ISSUES (4 surviving mutants = 3 gaps; 1 note)
