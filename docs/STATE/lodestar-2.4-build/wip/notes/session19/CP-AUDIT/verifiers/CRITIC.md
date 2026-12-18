# Critic / reconciler notes (label: critic) — POLARIS CP audit verification

Plan mode is active for this agent: this file is the only file written (it stands in for
`/tmp/claude-0/s/288750596897/scratchpad/cpv/critic/NOTES.md`). No worktree, no copy, no patch on disk.
Every check runs read-only against `/home/user/Schedule-Manipulation-Analysis-Tool-Experiment` (main 16368b22)
with `PYTHONPATH=<checkout>/src:<checkout>/tests`, `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`;
the audit's patch, where needed, is applied IN MEMORY (import hook).

Started 2026-12-17 20:05 UTC.

## Inputs read
- POLARIS-CP-AUDIT.md whole (357 lines).
- Five verifier note files (plan files a645e (F1), ab756 (F2-F3), a44d3 (F4-F6), adf58 (S4), ad779 (report-spec)) + the lead's plan.

## Disagreements / weak spots to settle by execution
1. report-spec: "no V2 SSI export in repo; the six 783-row exports are not V1/V2" vs F1 / F2-F3 / S4: ssi/'Large Test File2 UID_152 … All_Dependicies_SSI_2026-7-15.xlsx' is V2.
2. V1 float bins: is SSI == POLARIS ([76,28,10,13,32,294])? UID 5539 RF (docx 1.00 vs POLARIS 9.00): what does SSI say?
3. 782 vs 783 feeders.
4. Stored-date reproduction counts (audit 1657/1597; F4-F6 1649/1602; S4 1649/1576; F2-F3 1609/1597).
5. F1 negative half (n=1, SSI trace log inside Hard_File_updated_with_logic_reestablished.mpp).
6. F5 helper "133 regressions" (single verifier) — spot-check.
7. F4 interim note "17 notes / contradicts no-cry-wolf test" but S4's patched tests/web run had 0 patch failures — check.
8. F1 blast radius: tests in dirs nobody ran under the patch (guards, lodestar, desktop, installer, perf, top-level).
9. Section 3 census rows nobody verified (link types, leads, lags, deadline, OOS, task calendars, etc.).
10. Section 5 examples (UID 5344 / 5264 / 5535) vs SSI all-deps.

## Log (UTC, 2026-12-17; every line is a printed result of a run against main 16368b22, import path printed = the checkout's src)

- 20:06 SSI workbooks listed with openpyxl (python -I). `ssi/Large Test File UID_152_…All_Dependicies_SSI_2026-7-15.xlsx` Project col 'Large Test File';
  `ssi/Large Test File2 UID_152_…All_Dependicies_SSI_2026-7-15.xlsx` Project col 'Large Test File2'; 783 rows each. The six root-level 783-row
  exports are 'Large Test File' (6-23), 'Leveled', 'Leveled with Driving Slack', '(OVERALLOCATION FIXED)'. => report-spec verifier looked at the
  root-level six and MISSED the two under ssi/. Its "no V2 SSI export in the repo" is REFUTED.
- 20:07 V1/V2 vs SSI all-deps (SSI read alone, engine beside it):
  - ancestors of 152 by raw relationship closure: 782 (V1), 782 (V2); trace 783 = ancestors + endpoint; SSI UID set == trace both.
  - SSI start&finish == stored (<60 s): 783/783 V1, 783/783 V2. Engine slack min == SSI*480: 783/783 V1; 781/783 V2 (5268: 396318 vs 396317; 6123: 458769 vs 459249).
  - SSI zero 76 / 60, no negatives; engine exact-zero set == SSI zero set both; main on_driving_path 76 / 63 (extras 906=100, 7406=379, 7447=325 min; SSI 0.2083 / 0.7896 / 0.6771 d).
  - SSI-ONLY bins (incomplete per the file's % complete): V1 [76,28,10,13,32,294], V2 [60,25,20,11,17,302] == engine. near-critical 38/45, 13/11. SSI-only membership: shared 60, left 16, joined 0, 21.1 %.
  - V1 UID 5539: SSI 9.0 d = engine 9.0 (docx T6 prints 1.00). V1 UID 5535: SSI 79.0 = engine 79.0 (audit §5: "UID 152 engine 24 wd"). => the docx is wrong on both, and both explain the Figure 5 V1 bin differences (0-5/5-10 and 20-60/>60).
  - V1 UID 5344 = 97.44 wd, 5264 = 405.5 wd (cal 68 'ZIN Project Calendar'), both == SSI; the audit's "149.5 vs 144.5 wd" is not a value of either UID on the repo files (149.5: UIDs 7549, 3993…; 144.5: 5858, 5859).
  - 76-row V1 export UID set == V1 all-deps zero set.
- 20:08 Section 3 census on repo files (V1 / V2): links FS 2568/2565, SS 75/74, FF 59/59, SF 0; leads 1/1; positive lags 11/11; SNET 84, MSO 1, FNET 1 / none; deadlines 1/1;
  manual [6150]/[6150]; inactive 0/0; in-progress 108/92; links touching a summary 0/0. CONFIRMED.
  Differences: leveling_delay>0 tasks 7 / 12 (audit: 0 / 12; the underscore V1 save also has 7, a different UID set); calendars set on non-summary tasks 2 / 3 (audit "3 / 4");
  FS links whose successor started before the predecessor finished 0 / 3 (audit 0 / 2; definition-dependent).
- 20:08 stored-date reproduction, audit test's printing contract, non-summary:
  'Large Test File.mpp' <60 s 1649 (95.7 %), truncated-minute 1649, zero-dur mismatches 31, completed 23;
  'Large_Test_File.mpp' 1660 (96.3 %), 36, 23; 'Large Test File2.mpp' <60 s 1602 (93.0 %), truncated-minute 1576, 33, 23.
  => F4-F6 (1649 / 1602) used <60 s; S4 (1649 / 1576) used the truncated minute; both right. The audit's 1657 / 1597 reproduces on NO repo save under any of my four criteria; F2-F3's 1609 is not reproduced either.
- 20:09 SSI negative banding re-run independently (parse_mpp custom fields of Hard_File_updated_with_logic_reestablished.mpp: Text1 'Trace Log Field', Number1 'Driving Slack'):
  {'Path 01': 9, 'Path 02': 76, 'Path 03': 1}; Path 01 = 9 exact-zero rows; engine negatives (−2940 / −3420 min) all 'Path 02'; main on_driving_path 19, <=0 18, ==0 9, ==0 set == SSI Path 01 True; UID 14 (300 min) 'Path 02'. n = 1 file.
  The repo's own register already records this (AUDIT-2026-09-23.md A0923-CPM-023; REPAIR-PLAN U41: "the POSITIVE sub-day half … is an operator decision this unit does not take").
- 20:09 audit patch in memory (S4's runner; printed patched_files=4 display_dates=True):
  - tests/web/test_calendar_disclosure.py: 7 passed. => the "no cry-wolf" test does NOT go red under the F4 note (it renders one synthetic schedule); F4-F6's "contradicts the test" is a contract reading, not a failing test.
  - patched importer: V1 import_notes 17 (calendars used by tasks: 3, 68 only), V2 17 (3, 68, 79). model/schedule.py:71-72 says notes are empty for "every schedule in the committed corpus" — the patch makes that false with no test red.
  - display_dates vs the HEAD contract on the 11 committed goldens (<60 s vs stored): fixed 127, REGRESSED 69 — all 69 on the 7 Hard_File goldens (e.g. Hard_File UID 96 dur 480: stored/HEAD 07-08 17:00 → 07-09 08:00, patched 17:00 → 17:00); 0 regressions on the 4 Large goldens. Confirms F4-F6's mechanism (its 133 is over 15 inputs incl. .mpp conversions).
- 20:10 patched: tests/test_projects + tests/test_coverage_misc.py + tests/test_parity_report_sync.py: 1 failed (test_tp1_driving_tiers_floor_ragged_minutes_onto_ssi_day_axis, `assert 10 == 13`), 80 passed. => 7 F1-caused reds in total (2 engine + TP1 + 4 tests/audit), confirmed from three runs.
  No test under tests/guards, lodestar, desktop, installer, perf names a driving symbol (grep). Method limit for ALL verifiers: an in-memory patch is invisible to guards that read source as text.
- 20:10 Section 4 spot-checks on main: V1 6565 engine 2025-03-11 17:00 vs stored 04-30 17:00 = 36 weekdays (audit: 35); 7262 3 early; 5376 4 early (both files); 5669 LATE 7 / 27; 7260 1 early V1, exact V2;
  V2 5307 −1490.2 wall min; 6880/6881/168 −1490.1; 5307 descendants 49, 39 off ≥ 60 s, 19 at −1490. V1 project_finish stored 2028-09-29 08:00, wall = axis = 2028-09-28 17:00 (UID 6077). 1248 prints Fri 2023-08-04 17:00 for Mon 08-07 08:00.
  evolution main target 152: finish_delta_days 204, entered (7447,), left 14, no target_finish field; stored project-finish move 203 cd; UID 152 move 930 cd.
- 20:11 the seven fastapi-importing modules hold 584 tests (collect-only); S4's 2678 passed + 2 xfailed − 584 = 2096 => the audit's "HEAD 2,096 passed" is arithmetically consistent (both xfails are inside the excluded modules).
- 20:11 citations: ADR-0118 title "783/783 SSI parity" (within one working day, Leveled file) ✓; ADR-0128 inactive ✓; register rows CPM-001/002/027/029/030/032/045 ✓ (CPM-027's own row names "LTF UID 6077 and the finish 2028-09-28 17:00 for 09-29 08:00");
  D28 at AUDIT-2026-09-23.md:1230 ✓; line cites mspdi.py:650/653, xer.py:685, cpm.py:311, path_evolution.py:365/422/440, calendar.py:31/53 ✓; cpm.py 3,322 lines ✓; MPXJ 16.2.0 ✓; web/path.py:205-207 "an open decision (audit U41)" ✓; help.py:837 "so a row at 0.36 d is DRIVING" ✓.
- 20:12 docx tables read in memory (zipfile + ElementTree): T0 source 'Large Test File.mpp' / title 'Longstar Master IMS' / Revision 9, 14 => the audit's V1 is a later save of the Longstar-titled file, NOT the underscore file ('USA OTB Master IMS') — F4-F6's identification falls.
  T1 '+-16', '7' ✓. T6 UID 5539 RF '1.00'. T9 'Actuals removed 5 (5635, 5637-5640)', 'Actual starts moved earlier UID 6274 …'; repo pair: removed [5637..5640] (4), moved earlier [] (0); V2 future actuals [5533, 6956, 7262, 7277] ✓. T10 'Leveling delay not applied 0 / 12'.
- 20:13 goldens (ElementTree, python -I): fuse_ltf/Large_Test_File2.mspdi.xml.gz declares 17 unequal-weekday calendars and has UID 1549 on cal 79; 17 test modules name that golden. F4-c REFUTED claim confirmed.
- 20:14 tests/importers/test_project_start_precondition.py:175-182 read with `cat -A`: the `anchoring == ()` assert is dedented out of the `for name, sch in schedules:` loop, so it checks the LAST schedule only (F4-F6's side finding CONFIRMED). This is why the F4 note patch turned no test red: with the assert inside the loop, 17 notes on the LTF goldens would fail it.
- `git status --short` empty after every run; HEAD 16368b22; nothing in the audit package changed.

## Reconciliation (who was right where verifiers disagreed)
1. V2 SSI export: F1 / F2-F3 / S4 right; report-spec wrong (missed the ssi/ folder). So "V2 matches SSI" is PROVEN from the repo (zero-slack rows of the all-deps export), and the V1 bin dispute is SETTLED for POLARIS.
2. Feeders: report-spec right — 782 ancestors + the endpoint = 783.
3. F1 blast radius: 7 tests (F1 verifier); F2-F3's "exactly two" and S4's "2 + 4" are subsets of the directories each ran.
4. Reproduction rates: criterion-dependent; no verifier reproduced the audit's HEAD totals; do not pin any of these figures.
5. Which V1: the audit's V1 is not the underscore save (docx Table 0).
6. F4 interim note vs the no-cry-wolf test: the contract is broken but no test fails — a teeth gap, not a red test.

## Claims nobody could verify (stay UNVERIFIED)
- The audit's files' hashes; its Duet engine (cpm2.py) "1,723/1,723 and 1,722/1,722"; "37 / 34 tasks disagree off the path"; V1 leveling-delay 0 on its save; P6 LOE semantics; a 1-minute tolerance; figure titles/axes inside the PNGs; "+659 wd" (F2-F3 measured 658.76).
