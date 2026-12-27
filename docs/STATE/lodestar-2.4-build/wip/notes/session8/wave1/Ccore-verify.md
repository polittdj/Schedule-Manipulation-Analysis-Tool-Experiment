# Ccore-verify notes
started 05:04Z
## done
## next
- read briefs, set up copies
## 05:06Z setup
- copies: scratch/Ccore-verify/built (git archive 89e70076), pristine (7d8b0170). import proven: built/src/schedule_forensics/__init__.py
## item 2 DONE (probe_sentinel.py, built copy, live server, forms + /api JSON)
cmd: cd built && PYTHONPATH=built/src:built/tests:built/tests/lodestar python -u ../probe_sentinel.py
sentinels: Title/Name/task0, Subject Author Company Manager Category Keywords Comments LastAuthor Hyperlink(project), task Notes+Hyperlink, Text4 value nobody selects, left-out name, picker alias, unflagged (undrawn target 7)
result: every export (timeline pptx/pdf/xlsx; compare with target 5 (left out) and 7 (unflagged), switches on) NO leak; log labels no name;
 /api/target, /api/mapping 200 no-store, no never-word; 4 form routes 303 no-store; restore of all 9 exports 303, restored pages no name,
 27 re-exports after restore no leak. Only 'BAD' = probe's own over-strict line (left-out name in /api/state = page surface, allowed by 2.1(2)). NO DEFECT.
## item 3 DONE (probe_states.py): excel-only (both pages), one schedule unmapped/mapped, timeline schedule, pair no target, pair target+both on,
 gate state (CURRENT lane emptied) with state held, mixed pair (Excel into CURRENT) holding state -> OFF/OFF/clear offered & work,
 restored deck nothing held (clear + both OFF offered, set-target line), restored PRIOR + fresh CURRENT (unmapped/mapped) -> OFF/OFF/clear work.
 XOR check (plain line stands-for vs data-ls-option of a form) and G39 check (held target -> clear form; switch ON -> OFF form): RESULT: ALL OK. NO DEFECT.
## next: item 1 browser (scripting on) with Large Test File pair
## 05:09Z item 1 DONE (browser_e2e.py, Chromium scripting ON, in-process server on the built copy, Java bridge; output scratch/Ccore-verify/e2e/log.txt)
cmd: cd built && PYTHONPATH=built/src:built/tests python -u ../browser_e2e.py ../e2e
- Timeline: Large Test File.mpp via #lsFile (script upload) card in 8.0s; 28 lane / 17 flag options; Text1 + Flag2 'Plng Pkg' -> "47 flagged: 11 selected in 2 swimlanes, 36 left out";
  add field (ID) chip -> Remove -> gone; lane/flag kept; DATA 11 rows; pptx/pdf/xlsx 200 no-store.
- Compare: both .mpp, cards 10-12s; PRIOR chosen -> "Choose the CURRENT schedule's swimlane field and include flag to compare it with PRIOR." (gate works on real data);
  both chosen -> 11 uids; target 3907 typed -> "#lsSlack", named; (it is a summary -> both refusal sentences); show/change ON then OFF; DATA heads carry 3 slack columns
  while a target is set (switch-independent, by design); after clear the 3 columns gone; exports 200 no-store; 36 left-out names in NO compare export (0/0/0).
- Restore all six exports via #lsFileRestore with scripting on: each logged "Restored from <file>", timeline card "needs the file again" line, compare section keeps target + clear.
- browser pageerrors/console errors: [] 
- NOTE (not C-core): xlsx record sheets "Prior/Current schedule (restore)" carry header "Driving slack (working days)" with NO values even when no target was ever set (probe_g39.py) — stage B's fixed record schema; G39 "no value in any record" holds.
## 05:11Z item 4 DONE (probe_excel_pages.py, built vs pristine, Excel lists on Timeline + both Compare slots)
- all 6 exports (timeline/compare pptx pdf xlsx) BYTE-IDENTICAL; empty pages identical; Excel pages + /api/state differ ONLY by the inserted ls-plain line
  (timeline: "Load a .mpp to choose its swimlane field, its include flag and extra fields."; compare: + "— and, with a .mpp in both slots, to see driving slack."). NO DEFECT.
- test_record_2_2 etc.: green in the lead's 3373 regression run; not re-run (budget).
## 05:12Z item 5 mutants (mutate.py, copy scratch/Ccore-verify/mut, control 49 passed): M1..M6 all KILLED by the new file (names in run output)
- M7 (left_out_listed names task 0) SURVIVES new file + schedule_words/schedule/task0/studio_browser (185 passed) — EQUIVALENT on the page: _left_out_block
  (lodestar_studio.py ~2041) withholds the name again when the reason is the project summary task; probe_sentinel under M7: no TITLE anywhere. Note only.
- M8 M9 M10 M12 KILLED by the new file.
- M11 (counts(): left_out not distinct) SURVIVES new file (49 passed) + schedule_words/schedule/schedule_actions (139 passed). NON-EQUIVALENT:
  probe_m11.py (fixture, task 5 no lane AND <Active>0</Active>): built "6 flagged: 4 selected in 2 swimlanes, 2 left out";
  M11 "7 flagged: 4 selected in 2 swimlanes, 3 left out" -> GAP: no test has a task with two reasons.
## 05:18Z item 6: JS untouched (git diff --quiet), node --check ok; build --check current; rebuilt in copy == committed (sha 9fd8b48f...ee4934); pyz+py310 44 passed + 2 env-fails (copy lacked .githooks) -> after adding .githooks 2 passed
- 05:21Z static on built copy: ruff check src tests tools "All checks passed!"; ruff format --check "859 files already formatted"; mypy src "Success: no issues found in 195 source files"; bandit exit 0.
  py310 test (LODESTAR_PYTHON310 set) "10 passed in 11.62s"; 3.10.20 imports the 6 changed members FROM the rebuilt archive.
  test_onepager_page + test_onepager_surface_uid + new file + schedule_words: "180 passed in 36.55s".
- extra: probe_notes.py — the reader exposes no Notes/Hyperlink field (lane=std:Notes refused/ignored on both trees); lane=std:Name accepted on BOTH trees (pre-existing, names leave with the slide anyway).
- extra: probe_slackvals.py (HTTP, LTF pair, Text1+Flag2): targets 5377/4256 -> 'summary' refusal; 5770/6081 -> "None of the 11 selected tasks ... has a logic path"; so NO numeric slack value observed on the real pair (Flag2 selects summaries). UNVERIFIED by me: numbers on a real .mpp pair.
## VERDICT: PASS-WITH-ISSUES. Defect: CV-1 gap (M11 survivor). Notes: M7 equivalent; record-sheet slack header (stage B).
## STATUS: DONE — returned.
