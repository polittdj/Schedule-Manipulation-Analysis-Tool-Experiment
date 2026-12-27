# LX-V1 notes (verifier 1, lane LX, lead A181) — 2026-12-10
T = build/wt/LX (detached 2c32671f; M server.py, xlsx.py, web/app.py; ?? tests/reports/test_workbook_marking.py). I edit no tracked file.
Scratch: build/scratch/LX-V1/ — pre/ (git archive 2c32671f: src tests tools lodestar pyproject), post/ (cp of T's same dirs),
archive built in each copy (pre == T's committed pyz sha ae3c69fb…; post ab3972bb…).
## done
- read _COMMON, STAGE-RULES, LEAD-RULINGS-A181 whole (R-92), lanes/LX.md + AMENDED, LX-B.md / RETURN, the diff, the new test, xlsx.py whole.
- import trap: prints …/wt/LX/src/schedule_forensics/__init__.py
## in progress
- item 1: my own reproducer through the ARCHIVE under 3.10 (pre vs post)
## ITEM 1 — the original defect, my own reproducer, through the ARCHIVE as a program under python3.10 -I
(`scratch/LX-V1/ls_archive.py` + my reader `xr.py`; logs out/ls-pre.log, out/ls-post.log; inputs: an Excel list and an MS Project XML
schedule with the five marks + the sentinel in lanes, names, the title and the FILE NAMES; marking flipped by the real POST /marking;
the page's own strip sentence read back from /api/state)
- PRE (2c32671f archive == T's committed pyz): 54 workbook exports (t-excel K=1, t-excel K=6, t-sched K=1, t-sched K=7, c-excel K=6,
  c-sched K=1; list / compare + template + risks-template; cui, unclassified, cui) — EVERY sheet of all 54 says ADR-0113's CUI words,
  the 18 of the UNCLASSIFIED session included (strip there: 'Unclassified • no CUI controls asserted'). DEFECT REPRODUCED.
- POST: 36 CUI exports -> ADR-0113's words, and the 36 files are BYTE-IDENTICAL to pre's; 18 UNCLASSIFIED exports -> the sentence on
  every sheet's oddHeader AND oddFooter (6/7/11/13/1/1 sheets); CUI after the round trip == CUI before (sha). No feed text in any
  headerFooter block; every XML member parses; nothing left on disk in cwd / HOME; exit 0.

# LX-V1 (second run: the first was stopped after item 1 and three POLARIS probes) — 2026-12-10
- found: notes covered item 1 only; scratch holds pre/ post/ (post/src == T/src, `diff -rq` empty — re-checked), ls_archive.py,
  ls_restore.py, pol_probe{,2,3}.py and their logs. Plan: re-run each by myself once (verify by running), then items 2-7.
## run 2 — done so far (all under scratch/LX-V1/)
- post archive `build_lodestar.py --check`: current. ITEM 1 RE-RUN by me (out2/ls-post.log): 54 exports under python3.10 -I from the
  archive; 36 CUI == pre's bytes (sha), 18 UNCLASSIFIED carry the sentence; member-by-member diff of the 18 against pre: only
  `<headerFooter>` of xl/worksheets/* moved (0 bad). Program exit 0, nothing left in cwd / HOME.
- MUTANTS (mut/run_mutants.py -> mut/mutants.log; one working copy, restored after each): the builder's 11 re-made from their
  diffs: 11 RED by name. Mine 13: V1-V6, V8-V10, V12 RED by name; SURVIVED: V7 and V11 (POLARIS: the marking read ONCE at
  create_app — stale after POST /settings) and V13 (empty marking -> CUI: a hardening, equivalent on reachable inputs).
- strace of the lane's two test files (mut/strace-newtest.txt): 17 connect() — 15 to 127.0.0.1, 2 to nscd's unix socket; nothing
  else. The proxy's "www.google.com x3" during my mutant run: another agent's Chromium was running (ps); NOT this lane's tests.
- TEXT found by grep: LODESTAR's tour ("the Excel exports always keep it", web/lodestar_studio.py), lodestar/README.md ("The Excel
  downloads always keep the CUI marking."), README.md :401, the switch's title; ADR-0540 ruling (a) is what R-77 (2) reverses.
## in progress
- V7 in a standing copy mut/v7: candidate test files run one by one in the background (mut/v7-results.txt); then v7_behaviour.py.
## next
- POLARIS probes re-run (pol_probe / 2 / 3), CUI sha pre == post; docx (item 4); restore re-run; browser (JS on / off); start-up
  flags; gate (touched files one at a time, statics, 3.10).
## run 2 — results (each line: script -> log under scratch/LX-V1/)
- T1 TEETH (LAW 1 guard, POLARIS): V7 "marking read once at create_app" SURVIVES test_workbook_marking (10), test_exports (17),
  test_app (32), test_coverage_app_extra (26), test_airgap (5) (mut/v7-results.txt; test_audit_20260923_tst's 7 reds are my partial
  copy's — the same 7 red in the UNMUTATED copy, 3 passed / 9 xfailed on T). BEHAVIOUR (v7_behaviour.py): a session that starts
  UNCLASSIFIED, re-marked CLASSIFIED by the real POST /settings: page strip CUI, workbook still "Unclassified" (under-marked);
  the unmutated tree follows. Cause: `_polaris()` in the new test sets the classification BEFORE create_app and never changes it.
- POLARIS routes re-run (pol_probe/2/3 -> out2/pol-post*.log): 42 `_export_response` call sites, ALL reached in both markings
  (31 + 10 + ask); 41 xlsx-capable routes of 43 /export/ routes (2 are pptx-only). CUI 34/34 sha-identical to pre; UNCLASSIFIED
  34/34 the sentence on every sheet (1..11 sheets; K=1 and K=6 lists). pre: all 34 said ADR-0113 (defect reproduced there too).
- ITEM 4 (docx_probe.py): 28 .docx exports per marking; word/header1.xml and word/footer1.xml say
  'CONTROLLED UNCLASSIFIED INFORMATION (CUI)' in BOTH markings (reports/docx.py `_CUI_BANNER`). LODESTAR has no Word export.
- restore re-run (out2/ls-restore-post.log): 12 untouched exports (Excel list / schedule x cui / unclassified x xlsx / pptx / pdf)
  restore 303 and re-export the same bytes.
- N1 (join condition): on E-14-F2's ground (a restore that lowers the marking) the OTHER page's CUI Compare workbook: pre ADR-0113,
  post "Unclassified"; on E-14-F1's ground (f1_probe.py: a CUI export, `today` re-typed, restored in an UNCLASSIFIED session ->
  HTTP 500, list on the session): pre ADR-0113, post "Unclassified". The workbook was the one export that still over-marked there.
- browser (browser_probe.py -> out2/browser.log): real Chromium, JS on and OFF, the page's own Excel button and marking switch:
  cui -> ADR-0113, unclassified -> the sentence, cui again -> the first bytes; no request off the server; nothing on disk.
- start-up (startup_probe.py): 4 flag combinations, pre and post: up, exit 0, nothing left on disk; template follows the marking.
- hostile310.py (python3.10 -I, from the archive): five marks / sentinel / header codes escaped and read back; "" and "   " write a
  workbook with NO marking words (N2; unreachable through both call sites: constants).
- LibreOffice 24.2 print of a compare workbook (out2/lo): 52 pages each; unclassified: the sentence x104, ADR-0113 x0; cui: the reverse.
- routes: builder's 41 == the app's 41 xlsx-capable routes (comm: no difference).
- statics on T: ruff check rc=0; format rc=0 (2288); mypy rc=0 (195); bandit rc=0.
## in progress: gate.sh (31 named files, one per run) -> gate-results.txt
- gate DONE (gate-results.txt): statics rc=0 x4; 31 files, 30 rc=0; test_lodestar_pyz 2 expected lockstep reds. Red-before-green
  re-seen on the pre copy (7 failed / 3 passed); _TODAY_SHA == pre's bytes. Archive under strace: 0 connect, 1 execve.
## STATUS: DONE — FAIL (T1 TEETH on a LAW 1 guard; X1 TEXT; N1 join condition). LX-V1.json and LX-V1-RETURN.md written.
