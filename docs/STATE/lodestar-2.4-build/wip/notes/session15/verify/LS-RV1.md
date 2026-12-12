# LS-RV1 notes — re-verifier after fixer 1, lane S (lead A181) — T = wt/LS @ 1bd831ae
- Read: _COMMON whole, STAGE-RULES whole, rulings R-82/R-89/R-93/R-94/R-96/R-98 (lane S's), lanes/LS.md whole (R-93/94/98 amendments),
  LS-FIX1-RETURN + LS-FIX1.md, LS-V1.json, LS-B-RETURN.
- Launch text says "finish or redo ONLY ITEM 7" AND "you edit no tracked file": item 7 was FINISHED (LS-B-RETURN, R-96 confirmed,
  V1 HOLDS) -> I VERIFY item 7 (R-94 checks), edit nothing.
- Scratch: scratch/LS-RV1/
- Import trap: PYTHONPATH=T/src:T/tests -> T/src/schedule_forensics/__init__.py, 3.13.18 (printed).
- (a) FIX DIFF: V1's mut/tree = the PRE-FIX state (tools/restore test copies byte-equal to LS-FIX1's before-copies) ->
  scratch/LS-RV1/fix-src.diff, fix-tests.diff. src: __main__.open_browser win32 -> os.startfile itself (R-98 N1);
  server.py docstrings only (X1); session_payload `if "marking" in rec:` (F1, R-98); census pin += os.startfile (by name, R-98).
  tests: tools 13->19 (fixture plants rel/, +relative-named-first PATH, +T2, +T3, win32 case MOVED to startfile tests per R-98,
  darwin kept with the same asserts); restore: +kind assert (T4). No assert deleted or loosened except the win32 param that R-98's
  behaviour change obsoletes (replaced by stricter asserts: started==[URL], webbrowser never asked).
  Writer check for F1: build_payload writes "unclassified"/"cui" lowercase (session_payload.py line ~373) -> legit round trip unchanged.
- ITEMS 1-7 + touched files, one run each (scratch/LS-RV1/run-lane.txt): txlog 63, card 1, dates 35 (no skip: python3.10 on PATH),
  doors 18, marking 16, restore 11, tools 19 — all passed.
- IN PROGRESS: run-gate.txt (38 files = fixer's 33 + 5 restore-route/java-on-path files). NEXT: mutants (scratch/LS-RV1/mut.py: V1's 34
  verbatim, B10/V18/B14 anchors re-expressed, + R1-R9 on the fix) -> archive in a copy -> p7/p4/fuzz on 3.10+3.13 -> statics.
- GATE (scratch/LS-RV1/run-gate.txt, 38 files one at a time): 37 green; test_lodestar_pyz.py 2 failed / 34 passed = the lockstep
  pair (test_committed_pyz_is_byte_identical_to_a_fresh_build, test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim)
  -> REBUILD NEEDED. audit_cpm 50 xfailed (as designed).
- (b) MUTANTS (scratch/LS-RV1/mut-run.txt, copy scratch/LS-RV1/mt): V1's 34 + my R1-R9 on the fix = 43; ALL RED BY NAME, 0 not applied.
  V1's four survivors now red: V11b 5 named (tools [relative-named-first] x3 + T2 test; + shortcut first-run test), V19 1
  (test_the_opener_gets_no_relative_named_folder_on_its_path), V16 1 (test_an_opener_that_cannot_be_executed_...), V9 2 (restore
  banner [timeline]/[compare]). B10/V18/B14 anchors re-expressed (moved by N1) — red. R1..R9 red (marking: pre-fix rule 14,
  case-blind 2, ""/null/0-as-absent 4, sentence-names-the-cell 14, not said 16; win32: fallback 1, failure-as-opened 1, via
  webbrowser 2; census pin w/o startfile 1).
- Archive built in a COPY scratch/LS-RV1/arch (59 members; members == T's fixed sources, cmp). T's archive untouched.
- (c) F1 reproducer = V1's p7 'xlsx MARKING cell' rows, on the copy's archive (scratch/LS-RV1/probes/p7-310.txt, p7-313.txt):
  'CUI', '', 'Unclassified', 'cui ' -> after: marking=cui, toast "... and marking CUI applied to both pages." (before: unclassified,
  silent). GONE. 3.10 == 3.13 line for line. 0 HTTP 500.
- (d) item 7 (R-94) via p7: 7 other-shape data dates refused by name (xlsx cell, pptx record, record-less deck alt text), session
  unchanged (kept.xlsx, unclassified); windows of another shape -> no window (R-96); identical on 3.10 and 3.13.
  items 4/5 via p4 new 310/313: identical to each other and to V1's NEW output. fuzz (53 hostile records) 3.10 == 3.13:
  45 restored / 6 refused by name / 3 parse-refused; only change vs V1: marking list/dict/'CUI' now CUI + said (the F1 fix).
- item 1 (E-08-F1) via V1's rig (scratch/LS-RV1/i1/matrix.txt; python3.10 -I, env -i, strace, 49 names planted in ./ and ./rel):
  9 PATH shapes (dot, empty, rel, dotlast, midempty, onlydot, unset, safe-ctl, safe+--no-browser): MARK none in all; execve only
  python3.10, /usr/bin|/bin gio (full path), and in safe-ctl the safe xdg-open by full path with PATH=<safe>:/usr/bin:/bin;
  'No browser was opened: open http://127.0.0.1:<p>/launch' where no opener qualifies; connect() 0 in every case.
- IN PROGRESS: p2 (item 2, Chromium) then p5 (items 5/6, Chromium) -> then statics + 3.10 compile.
- item 2 (E-07-F1) p2 new, real Chromium 158 (probes/p2-new.txt): 24 of 24 foreign vectors leave the analyst's sentence; own
  navigation 200 (sentence shown), own fetch 200, followed link lands — identical to V1's NEW.
- items 5/6 p5 new (probes/p5-new.txt): identical to V1's NEW (file card census hostile == twin, scripting on/off; restore sentence
  on the landed page, 0 <b>; typed date refused, session unchanged; 0 Upgrade requests, 0 >= 400). item 3: doors test + B3 red (2).
- STATICS (statics.txt): ruff check . rc 0; format 2276 already formatted rc 0; mypy src/ 195 no issues; bandit rc 0.
- 3.10: the 6 changed src modules parse (feature_version 3.10) and compile under python3.10 (py310-compile.txt);
  test_lodestar_py310.py on the COPY's fresh archive: 11 passed. test_lodestar_pyz.py in the copy: lockstep pair PASS; 2 failed
  = copy artifact (the copy has no .githooks/pre-commit) — not T's.
- Writer: build_payload writes window/today via date.isoformat() and marking 'cui'/'unclassified' only (read); tests+src census of
  written "marking": cui / unclassified only.
## STATUS: PASS. No tracked file edited (git status: the same 13 entries). REBUILD NEEDED (T's lockstep pair).
