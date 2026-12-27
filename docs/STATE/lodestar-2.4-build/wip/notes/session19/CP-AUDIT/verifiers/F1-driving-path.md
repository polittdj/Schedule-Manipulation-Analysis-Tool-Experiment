# F1-driving-path verifier — working notes (plan-mode: this is the only file I may write)

Started 2026-12-17 17:50 UTC. Repo checkout /home/user/Schedule-Manipulation-Analysis-Tool-Experiment @ 16368b22 (read-only).

## Method constraint (plan mode)
Plan mode is active for this session: no worktree, no scratch copy, no NOTES.md under cpv/.
All executable checks are run READ-ONLY against the pristine checkout (PYTHONPATH=<checkout>/src:<checkout>/tests,
python -B, PYTHONDONTWRITEBYTECODE=1, pytest -p no:cacheprovider). The audit's F1 hunk is applied IN MEMORY by an
import-hook that rewrites the two F1 lines of engine/driving_slack.py at load time (no file touched).

## History read (QC-2)
- ADR-0011 D3: DRIVING = slack <= 0 (to the minute).
- ADR-0032 D1 (2026-06-12): chose the whole-day floor ("< 1 working day = DRIVING") because of the operator's
  "4 driving tasks vs ~66 in MS Project + SSI". Premise stated: "SSI's display axis is whole days".
- ADR-0045 (06-16) span-snap; ADR-0116 (06-24) removed it (misdiagnosis: it was a leveling-state date mismatch);
  ADR-0117 lunch-aware offsets; ADR-0118 successor-calendar free float -> 783/783 within a day, path 61/61.
- ADR-0168 (07-08): records that the engine's on_driving_path set on Hard_File is 22 vs SSI Path 01 = 9
  "which SSI files under Path 02/03"; gates the strict zero set only.
- AUDIT-2026-09-23 A0923-CPM-023 / finder F-SSI-002 / unit U41: ALREADY RECORDED that DRIVING admits positive
  sub-day slack, that ADR-0032's premise "is contradicted by every committed SSI output", that the original
  4-vs-66 witness is uncommitted (UNVERIFIED), and that the POSITIVE sub-day half is "an operator decision this
  unit does not take". U41 itself = negative slack shown as '0 days' (presentation only).
- ADR-0554 (2026-12-02, v1.0.306): "Amends ADR-0032 D1's premise that SSI's display axis is whole days (the tiers
  it set are unchanged)"; /path "Driving Slack <= x d" filter now compares exact minutes (60 not 61 on leveled);
  help text says a 0.36 d row is tiered DRIVING although SSI Path 01 holds only exact zeros.

## Executed checks
E1 (17:52) repo files vs audit census — parse_mpp on 00_REFERENCE_INTAKE/mpp:
  V1 'Large Test File.mpp'  status 2025-02-07 17:00, 2126 tasks / 2702 links, UID152 finish 2026-10-02 12:00
  V2 'Large Test File2.mpp' status 2025-03-10 17:00, 2125 tasks / 2698 links, UID152 finish 2029-04-19 10:06
  => identical to the audit's census; repo copies stand in. (sha256 V1 25a75124..., V2 2a481131...)
E2 main rule, focus 152: V1 trace 783, on_driving_path 76, exact-zero 76, no sub-day.
  V2 trace 783, on_driving_path 63, exact-zero 60; extras 906=100 min, 7406=379, 7447=325. (audit figures exact)
E3 SSI exports in repo (independent oracle; openpyxl read):
  - ssi/Large_Test_File_UID_152_..._2026-7-8-8-45-50.xlsx: V1, focus 152, 76 rows, all 0 days ("<= 0 d" run). (dup at intake root)
  - ssi/Large Test File UID_152_..._All_Dependicies_SSI_2026-7-15.xlsx: V1, 783 rows, 76 zero. engine minutes == SSI*480 on 783/783.
  - ssi/Large Test File2 UID_152_..._All_Dependicies_SSI_2026-7-15.xlsx: **V2 export EXISTS in repo**, 783 rows, 60 zero;
    SSI Driving Slack 906 = 0.2083 d (100 min), 7406 = 0.7896 d (379), 7447 = 0.6771 d (325) == engine minutes exactly.
    Engine strict (<=0) set == SSI zero set 60/60; main on_driving_path has the 3 extras. 781/783 minutes equal
    (5268 off 1 min, 6123 off 480 min = the known one-day junction row).
  - '(OverAl Fixed)' 2026-6-24: project 'Large Test File Leveled (OVERALLOCATION FIXED)', focus 152, 783 rows all-deps,
    UID152 finish 2026-10-09 15:13 = the LEVELED variant, not V1/V2. 60 zero, 7405 = 0.3604 d.
  - all-dependencies exports label EVERY row 'Path 01' (single band) -> the label is uninformative there.
  - Banded exports (4 of 24 workbooks): Path 01 == exact-zero set in 4/4; sub-day rows are 'Path 02'
    (Hard_File UID 14 0.625 d x2 exports; Leveled (b) UID 7405 0.3604 d). No banded V2 export in repo.
E4 audit synthetic test_f1_sub_day_slack_is_not_on_the_driving_path: FAILS on main ({1,2,3} != {1,3}), PASSES with
  the F1 hunk applied in memory (probe _classify(30) -> SECONDARY). tied-branches test passes both.
E5 the 4-vs-66 premise: on V1 focus 152, swapping the stored-date conversion for a CONTIGUOUS-day project-calendar
  one (the pre-ADR-0117 basis) gives exact-zero = **4** (sub-day 9: 60..420 min), whole-day<=0 = 13;
  the current segment-aware basis gives exact-zero 76 = SSI 76. So the "4" is reproduced by the lunch-hour
  over-count alone. (First attempt used datetime_to_offset as "legacy" and showed no change — that probe could not
  fail: datetime_to_offset has been segment-aware since ADR-0523. Redone with day_segments=().)
  Caveat: reconstruction on today's engine, not the 2026-06-12 commit (shallow clone, 51 commits); the original
  witness file/focus is not recorded; "~66" not reproduced (SSI = 76 on this file).
E6 path evolution V1->V2, target 152: main entered [7447], left 14, volatility 19.5 %; F1-patched entered [], left 16,
  volatility 21.1 % (finish_delta_days 204 in both = F2, not my slice).
E7 strict-zero vs main against every committed SSI oracle:
  TP1 (operator's SSI run in docs/PARITY-REPORT.md:454-470; SSI live path 10 UIDs, ragged 11/12/13 at 0.63/0.63/0.38 d):
     main on_driving_path 13 (extras 11,12,13 = 300/300/180 min); exact-zero == SSI 10.
  Hard_File, Hard_File_updated (ssi_hardfile_uid155): SSI Path 01 = 9; main 10 (extra UID 14, 300 min, SSI Path 02); strict == SSI.
  Leveled uid152 (ssi_uid152_leveled): SSI Path 01 = 60; main 61 (extra 7405, 173 min = SSI 0.3604 d Path 02); strict == SSI.
E8 NEGATIVE slack — the audit's rule is `slack <= 0`: on 00_REFERENCE_INTAKE/mpp/Hard_File_updated_with_logic_reestablished.mpp
  SSI's own banded trace log (Text1/Number1) has Path 01 = 9 exact-zero rows; the 9 negative rows (-6.12 / -7.12 d) are
  'Path 02'. main on_driving_path 19, audit rule (<=0) 18, exact ==0 9 == SSI. So "Path 01 = zero (or negative)"
  is WRONG on the negative half; the audit's two files have no negative slack so its 136/136 could not see it.
PARITY main (17:55-18:05): 280 passed, 9048 deselected.
PARITY f1patch (18:05-18:13): 280 passed, 9048 deselected -> NO parity pin / golden moves (goldens already gate the strict zero set).
tests/engine main: 1318 passed. tests/engine f1patch: 2 failed (test_subday_slack_is_driving_like_ssi_displays_it,
  test_ragged_span_chain_stays_on_the_driving_path), 1316 passed -> the audit's two, exactly, FOR tests/engine.
E9 tolerance: smallest non-zero |slack| focus 152: V1 480, V2 100, Leveled 173 min; no exact-zero path task carries seconds.
  V2 UID 5268 engine 396318 vs SSI 396317.0 min: stored 15:17:48 / 08:50:06 -> successor 11:48:36; _stored_offset rounds each
  endpoint to the nearest minute -> +-1 min noise on second-bearing links, in EITHER direction. A 1-minute tolerance
  fixes one direction and breaks the other; no SSI row with 0<|slack|<0.005 d exists (ADR-0554 UNVERIFIED list).
E10 band edges after the audit hunk: DRIVING exact, SECONDARY/TERTIARY still floored. V2: SECONDARY 46 vs exact
  0<slack<=10 d 45 (UID at 5218 min = 10.87 d floors in); a 9972-min row (20.78 d) floors into TERTIARY. Mixed rule.
E11 history, the operator's own SSI run on TP1 the day ADR-0032 landed (docs/STATE/SESSION-LOG.md:1262-1274,
  docs/PARITY-REPORT.md:454-470): SSI live driving path = 10 tasks at 0 days; ragged 11/12/13 shown by SSI at
  0.63/0.63/0.38 d; "SSI's <= 0d filter uses the exact value, so completed ragged tasks drop from that view";
  "the updated build showed 13/18 DRIVING (pre-update it showed 10)". So the pre-ADR-0032 strict build equalled
  SSI's 0-day path (10) and the floored build did not (13) — the premise "SSI's display axis is whole days" was
  contradicted by SSI on the day it was adopted. E7 re-executes it today: exact-zero == those 10.
  E5 shows ADR-0117 alone (segment-aware offsets) moves V1/152 from 4 to 76; ADR-0118 not needed for it.
  The F1 hunk applies cleanly to main 16368b22 (git apply --check; lines 159 / 396 as cited).
E12 rendered on main, V2 uploaded through /upload: /api/driving?target=152 -> 783 rows, DRIVING 63; 906/7406/7447 served
  {0.21, 0.79, 0.68 d, tier DRIVING, on_driving_path True}; /driving-path take "62 activities sit at 0 days of driving
  slack ... the driving path itself" (SSI: 59 besides the focus).
E13 report docx: V2 near-critical table lists 906 RF 0.21, 7447 0.68, 7406 0.79 (audit's quote exact).
BLAST (f1patch, 18:19-18:31) tests/test_projects tests/audit tests/ai tests/reports tests/importers tests/model
  tests/exhibits tests/test_coverage_misc.py: 7 failed, 3301 passed, 1 skipped, 101 xfailed. Re-run of the 7 on main:
  - 2 are PRE-EXISTING on main (tests/reports/test_pdf_export.py x2 — pdfdetach quoting in this box), not F1.
  - 5 are F1-caused, all MISSED by the audit (it ran engine/importers/model/parity only):
    tests/test_projects/test_battery.py::test_tp1_driving_tiers_floor_ragged_minutes_onto_ssi_day_axis (assert 10 == 13)
    tests/audit/test_audit_20260923_cpm.py::test_a0923_cpm_023_... (XFAIL -> Failed: control "a no-negative trace mis-counts its 0-day band")
    ...::test_a0923_cpm_026_... (XFAIL -> Failed: precondition "323 is no longer on 321's driving path")
    ...::test_a0923_cpm_038_... (XFAIL -> Failed: precondition "the stated re-solve no longer moves 411's tier")
    ...::test_a0923_cpm_039_... (XFAIL -> Failed: precondition "subday's on-path rows moved: [2, 3], want [1, 2, 3]")
tests/web f1patch launched 18:32 (3072 tests).
## Verdict sketch (F1)
- code sites / consumers: CONFIRMED (159, 396; driving_path, driving_path_between, _target_path_set, drag, recommendations,
  ai/driving_facts, web/driving, web/evolution).
- positive sub-day slack is not SSI Path 01: CONFIRMED (4/4 banded exports, TP1 SSI run, V2 all-deps zero set).
- "zero (or negative)": negative half REFUTED on the one banded SSI output with negatives (E8, n=1).
- history "premise was a date-basis problem": substantially CONFIRMED by reconstruction (E5, E11); original witness uncommitted.
- NOT NEW: it is the positive half of A0923-CPM-023 / F-SSI-002, parked in U41 as "an operator decision"; ADR-0554 D3 restates it.
- fix: right direction, incomplete: (a) 5 more tests (+ web TBD), (b) negatives, (c) band edges still floored (E10),
  (d) help.py:837 + METRIC-DICTIONARY + /path explainer + ADR-0032/0554 + PARITY-REPORT TP1 + docstrings say the old rule,
  (e) "keep the day display (whole days floored)" is stale — display is two decimals since ADR-0554.
- tolerance "<= 1 working minute": UNVERIFIED; minute rounding noise cuts both ways (E9); recommend exact, no tolerance.
tests/web f1patch (18:32-19:14): 3 failed, 3066 passed, 3 skipped. Re-run on unpatched main (19:16): the same 3 fail
  (test_onepager_caption_browser x2, test_r10_performance_contract[jarvis]) -> pre-existing in this box, NOT F1.
  => tests/web: zero F1-caused failures.
The shipped /path explainer (web/path.py:200-207) already says: "The Tier column still bands whole working days
  (ADR-0032): an activity under one day of slack is tiered DRIVING although SSI's Path 01 holds only the activities at
  exactly 0 — an open decision (audit U41)". So F1 is a KNOWN, DISCLOSED, OPEN DECISION, not a new discovery.
driving_slack.py is byte-identical on the #738 build branch checkout (/home/user/b738); LODESTAR.pyz carries no driving file.

## Final blast-radius table for the audit's F1 hunk (engine-only)
| suite | main | F1 hunk | F1-caused |
| -m parity | 280 passed | 280 passed | none; no golden moves |
| tests/engine | 1318 passed | 2 failed / 1316 | the audit's two |
| test_projects+audit+ai+reports+importers+model+exhibits+test_coverage_misc | (7 re-run: 2 fail) | 7 failed / 3301 | 5 (TP1 battery; cpm_023/026/038/039 controls) |
| tests/web | (3 re-run: 3 fail) | 3 failed / 3066 | none |
Not run under the patch: tests/guards, lodestar, desktop, installer, perf, other top-level tests/test_*.py (no driving symbol by grep).
Blind spot: a test that starts Python in a subprocess would not carry the in-memory patch (the subprocess users found are
JS/node and process-lifecycle tests). Tree `git status --short` empty after every run.

## Recommended plan for F1 (for the lead)
1. Operator decision + ADR superseding ADR-0032 D1 (and ADR-0554 D3): driving path == exactly 0 driving slack (SSI Path 01).
   Decide the NEGATIVE half in the same ADR, with U41 (SSI banded evidence n=1 says negatives are Path 02).
2. Red-first parity pins from committed SSI outputs (fail on main today): on_driving_path set == SSI Path 01 on Hard_File (9, main 10),
   Hard_File_updated (9/10), Leveled 152 (60/61), Large Test File2 152 (60/63 — from the in-repo all-deps export's zero rows),
   TP1 43 (10/13), logic-reestablished 155 (9 — only if negatives are excluded).
3. Engine: _classify + on_driving_path on exact minutes; decide the 10 d / 20 d edges (exact minutes vs floor) in the same change.
4. Rewrite 3 rule tests (engine x2, TP1 battery) + re-derive the controls of cpm_023 / 026 / 038 / 039; docs: help.py:837 ->
   regenerate METRIC-DICTIONARY, web/path.py explainer, driving_slack.py docstrings ("61/61" -> 60), PARITY-REPORT TP1 note.
5. No tolerance. If seconds noise matters, carry seconds in _stored_offset rather than adding a tolerance.

