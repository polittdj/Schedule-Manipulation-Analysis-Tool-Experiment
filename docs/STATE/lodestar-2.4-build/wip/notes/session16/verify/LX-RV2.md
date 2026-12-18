# LX-RV2 notes (re-verifier after fixer 2, lane LX, lead A182) — started 2026-12-11 01:05Z
T = build/wt/LX (detached 2c32671f; lane STAGED: 11 files; fixer 2's work UNSTAGED: 3 test files). I edit no tracked file.
Scratch: build/scratch/LX-RV2/ (mut = copy of T minus .git, 00_REFERENCE_INTAKE symlinked read-only; pre = git archive 2c32671f src).
Read WHOLE: _COMMON-S16, STAGE-RULES, LEAD-RULINGS-A181 (R-74..R-100), LEAD-RULINGS-A182 (R-101..R-108), lanes/LX.md (+R-92/R-97/R-108),
LX-V2 md/json/RETURN, LX-FIX2 md/RETURN; others (B, V1, FIX1, RV1) read as testimony.
import trap: PYTHONPATH=T/src:T/tests -> .../wt/LX/src/schedule_forensics/__init__.py (printed 01:07Z).
## (a) fixer 2's diff (`git diff`, unstaged = its own hunks): 3 test files.
- tests/lodestar/test_lodestar_frame_browser.py: comment above _OVERCLAIM + docstring of
  test_no_lodestar_copy_says_the_marking_reaches_every_export ONLY (no code, no assert, regex unchanged).
- tests/reports/test_workbook_marking.py: additions only (docstring para, Path + studio_config imports, _TRUE/_FALSE, 2 new tests).
- tests/web/test_workbook_marking_per_request.py: additions only (docstring para, 3 imports, _GOLDEN, floor 41, _workbook_routes,
  _load_everything, test_every_workbook_route_follows_post_settings). No src touched. No assert deleted or loosened.
## in progress: mutant campaign (V2's 26 re-aimed to my copy) in background -> scratch/LX-RV2/run/campaign.out, mutants.log
## (b) verifier 2's 26 mutants (V2's scratch/LX-V2/probes/mutants.py, paths re-aimed to my copy; each applied to the COPY, one at a
time, restored after; `diff -rq T/src mut/src` empty after) — 01:07-01:20Z, run/campaign.out + run/mutants.log
- CONTROL (unmutated copy): test_workbook_marking 12 passed · per_request 3 passed · test_exports 17 passed.
- 26 of 26 RED BY NAME: B-mA, B-mB_ls_loop, B-mB_ls_risk, B-mB_pol, B-mC_ls, B-mC_pol, B-mD, B-mE, B-mF, B-mG_ls, B-mG_pol, B-m7,
  B-V7, B-V11, W1a, W1b, W2..W11. THE TWO SURVIVORS OF V2 NOW RED: W1a and W1b each by
  tests/web/test_workbook_marking_per_request.py::test_every_workbook_route_follows_post_settings (the only red: fixer 2's test).
  B-V7 / B-V11 red in all 3 per_request tests. (W11 is NOT red in the new test — it loads schedules — but red by name in 4 others.)
- MINE (probes/extra.py, per_request only): R1 a new /export/xlsx route that calls render_xlsx itself (bypasses _export_response)
  -> RED (test_every_workbook_route_follows_post_settings: the route-table cross-check); R2 only the drill stems under-mark in CUI
  -> RED; R3 only the what-if stems keep the old defect -> RED.
- T-X1 text reverts (re-created from RV1/FIX2's description: each file back to its 2c32671f text, one at a time, in the copy):
  lodestar_studio.py (the tour), lodestar/README.md, README.md -> each 1 failed / 11 passed,
  test_workbook_marking.py::test_the_shipped_sentences_say_the_workbook_follows_the_marking. lodestar_shell.py (the title) ->
  test_lodestar_frame_browser.py::test_the_marking_switch_says_page_and_powerpoint[cui] / [unclassified] red (2 failed / 47).
## (c) verifier 2 had 0 PRODUCT findings: no PRODUCT reproducer to re-run. (d) the lane's ORIGINAL reproducer once more, my own probes:
- LODESTAR (probes/ls_repro.py: archive as a program under python3.10 -I; input list written by openpyxl, hostile file name;
  my zipfile+ET reader; POST /marking cui -> unclassified -> cui; strip read from /api/state). post archive built in my copy:
  sha 693da9cb… (== V2's post: no src change since); pre = T's committed pyz ae3c69fb….
  PRE: UNCLASSIFIED step (strip Unclassified) -> all 3 workbooks (onepager 6 sheets, template, risks-template) ADR-0113 = DEFECT.
  POST: UNCLASSIFIED -> every sheet '&CUnclassified • no CUI controls asserted' header AND footer; CUI steps byte-identical to PRE
  (9046a212…, 4ba6e6e2…, 51bc835c…, both CUI steps). exit 0, nothing left in cwd / HOME.
- POLARIS (probes/pol_repro.py; create_app, golden pair, real POST /settings): PRE UNCLASSIFIED (strip UNC): analysis/Project5,
  trend, onepager-template all ADR-0113 = DEFECT. POST: all three UNC on every sheet; CUI steps byte-identical to PRE
  (ace08f99, decd7879, 4ba6e6e2). .docx analysis: ADR-0113 header in BOTH markings, pre and post (item 4, recorded, not the lane's).
  The UNCLASSIFIED template is byte-identical across the two programs (82a396b0…).
## (e) gate on T (01:22-01:25Z, probes/gate.sh -> run/gate-results.txt; import printed under T)
- one file per run: test_workbook_marking 12 · test_workbook_marking_per_request 3 · test_lodestar_frame_browser 49 · test_exports 17 ·
  test_record_2_2 22 · test_onepager_deck_exports 30 · test_export_endpoints 7 · test_lodestar_py310 11 (real 3.10) · test_lodestar_pyz
  2 failed / 34 passed = the EXPECTED lockstep reds (…byte_identical_to_a_fresh_build, …members_are_exactly_the_allowlist…): REBUILD NEEDED.
  The three CUI tripwires (record_2_2, deck_exports F3, test_exports) green with NO pin touched by fixer 2.
- ruff check rc 0 · ruff format --check rc 0 (2289) · mypy src/ rc 0 (195) · bandit rc 0.
- 3.10 probe: python3.10.20 -I: xlsx.py + server.py parse (feature_version 3.10) and compile; render_xlsx from the POST archive with
  marking 'U & <x>' -> both sheets '&amp;CU &amp;&amp; &lt;x&gt;' header and footer. The archive also ran as a program under 3.10 (d).
- T at the end: the same 11 staged files; unstaged = fixer 2's 3 test files only; I wrote nothing in T.
## NOTE: the proxy refused www.google.com 6x during my extra-mutant run (pytest of per_request only, no browser started by me);
  other agents' Chromium share the machine (R-98's N6 ground). Not attributed; LODESTAR's own run opened nothing I could see (not traced).
## STATUS (01:26Z): PASS. Nothing reopens the lane. Carried by ruling: X2 (lane S's toast), J1 (the join test) — carry-in JOIN (R-108).
## UNVERIFIED: real Microsoft Excel / Windows; the operator's own .mpp (gone, R-101); LibreOffice print not re-run by me (V2's 862 pages carried).
