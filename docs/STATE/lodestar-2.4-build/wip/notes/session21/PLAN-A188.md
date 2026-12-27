# LODESTAR 2.7.0 — build 2 of 3 (numbers and data) — PLAN (lead A188, Opus 5.5)

## Context
- The operator's request (NEXT-BUILD-REQUEST.md, 2026-12-18) is split into three builds. Build 1 (2.6.0, ADR-0577,
  PR #762) was squash-merged as `da131f94` after the operator's PASS on test1. The record of that is on **PR #763**
  (docs only, CI running). It is NOT on `main` yet. ADR-0577 §11 still says "not reported".
- Build 2 covers:
  - **item 2:** the UID of the predecessor(s) that pushed each slipped task (immediate only; from the logic; "don't assume");
  - **item 9:** a Timeline built from several schedules (identity = file + UID; each export names the file);
  - **item 10:** added fields go to Excel only, never PowerPoint or PDF;
  - two debts: **A** (REVIEW-B N2: an in-progress task with no Stop date is drawn unshaded and nothing says so) and
    **B** (a list year 0002–0099 is read as 20yy).
- **Rate limits:** `get_session` returned NO `rate_limit_info` this session. Fable's headroom is UNVERIFIED. The last
  reading was 2026-12-18: Fable at 91 %, weekly reset 2026-12-24 05:00Z. A187 advised starting build 2 after that
  reset. This session started earlier, so it uses A187's fallback: Opus 5.5 high leads, and Fable is kept for the ONE
  verifier if the operator confirms it has room.

## What the reconnaissance proved (4 Opus readers, read-only; probes in scratchpad/recon/)

### Item 2 (driving predecessor)
- Nothing in the repo names a driving predecessor per task. MSPDI stores no "driving" flag. The SSI exports give slack to
  one focus task only. So **there is no direct oracle**.
- The per-link arithmetic IS checkable against SSI's own numbers:
  - 99/99 links on both SSI-matched Hard_File goldens;
  - LTF 782/782; LTF2 781/782 (cause of the 1 UNVERIFIED).
- "Slipped" exists only on Compare: `_status`, finish delta > 0 (`reports/onepager_compare.py:479-486`). The Timeline
  has no slip notion.
- The definition changes the answer (counts on LTF→LTF2, 713 slipped tasks):
  - 617 driving AND moved;
  - 41 driving but did NOT move;
  - 147 moved but NOT driving;
  - 20 ties.
- 55 slips have no predecessor at zero slack (the task's own duration or progress, a constraint, leveling, out of sequence).
- 88 slipped tasks are started; 27 of them show a "driving" FS/SS predecessor that is history, not a push.
- The reader does not read LevelingDelay. Project5's 20 leveled tasks would otherwise read as "no predecessor".
- The engine's `path_evolution._driving_slip` (largest upstream slip) is exactly the "assume" the operator forbade.
  It is not reused.

### Item 9 (several schedules)
- Today the Timeline holds ONE document (`LodestarState.onepager`).
- The same UID in two files gets the SAME key today (probe: 6/6). A naive merge fuses or name-keys rows.
- Build 1's Schedule column is one value per document, so it cannot carry a per-task file.
- The file NAME alone is not unique (probe P-J fell). The identity needs an ordinal tie-break or a refusal of a second
  file with the same name.
- A merged document that holds no schedule falsely reports its data date as "unrecorded" (P-H).
- The memory bound (`MAX_HELD = 4`) would not see schedules held inside parts (P-K).
- A 2.6.0-written export restores on this tree (P-E, run against the released pyz from `da131f94`). 2.6.0 refuses a
  format-5 record by name (P-F).

### Debt A
- Reproduced on `TP1_Library_Progressed.xml`: UIDs 14/21/22 are unshaded, and no notice appears.
- All 37 no-Stop in-progress tasks in tracked files come from generator-written XML (no SaveVersion). All 20
  MS-Project-written ones carry Stop.
- "percent × duration" mismatches MS Project's Stop on 11 of 20 tasks (barred by ruling 24).
- "ActualStart + ActualDuration" matches 19 of 20. EVM1 UID 17 refutes it as universal.

### Debt B
- `onepager._year` adds 2000 to the digit VALUE. Results:
  - '3/1/0026' → 2026;
  - '0026-03-01' reads year 26 but is labelled "3/1/26" (two-digit label);
  - **NEW, a third defect:** the two-digit pivot disagrees by spelling. '3/1/75' → 2075, but '1-Mar-75' → 1975.
- A blanket refusal of years before 1000 is ruled out. ADR-0570 makes them legal, and CI caught exactly that in build 1.

## Rulings (operator answered 2026-12-20: item 2 = driving AND moved; keep 6 fields; debt A = notice; 2-digit year = pivot 1969–2068)
1. **Item 2 rule — "driving now AND moved".**
   - For each SLIPPED Compare row (finish later), take X's immediate in-network predecessor links in CURRENT.
   - Compute each link's relationship slack with the replica's own arithmetic, lifted into one public function.
   - DRIVING = the links at the minimum, if under 1 working day.
   - PUSHED = driving links whose controlling end moved later since PRIOR: finish for FS/FF, start for SS/SF.
   - All ties are listed. A link that is new since PRIOR is listed as "logic added".
   - With no qualifying predecessor, the export gives a named reason, never a guess: own duration/progress, constraint,
     leveling delay (the reader gains LevelingDelay), out of sequence, no predecessors, unmeasurable lag, logic via a summary.
   - For a STARTED task, FS/SS links are never a push.
2. **Item 2 scope.**
   - Any held schedule: .mpp, or MS Project XML (which is what a .mpp becomes).
   - Refused by name for Excel/PPTX/PDF lists.
   - Shown in the Compare DATA drawer, the Excel export and the change log as UIDs only (an undrawn predecessor's name
     never leaves). NOT on the slide or PDF.
   - **Not restorable:** a restored Compare says by name that the predecessors need the schedules loaded. Record format
     4 is unchanged.
3. **Item 9.**
   - LODESTAR-only "parts + merged view". `LodestarState.onepager_parts` holds per-file documents exactly as today.
     `st.onepager` = `lodestar_schedule.merge(parts)`.
   - Items gain `file`. Keys are prefixed by file only when there are 2+ parts, so ONE file stays byte-identical.
   - Identity = (file name, ordinal). A second same-named file is numbered "Schedule.mpp (2)".
   - The shared lane/flag mapping applies to every file. A file lacking those fields is refused by name at add time.
   - Data date = the latest status date among the parts. Any part unrecorded → the computer's date, said on the page.
   - Swimlanes with the same name share one band.
   - Record **format 5** (one format-4-shaped record per file) only for 2+ files. One file still writes format 4.
   - The slide/PDF source line names the files. The per-task file goes in the Excel/DATA "Schedule" column.
   - `bound()` learns the parts. Undo/redo captures them.
   - Compare stays one prior against one current. `model/` is untouched (POLARIS² inert).
4. **Debt A — notice, no number.** Add a third `unshaded_why` reason: "in progress, the file records no Stop date".
   It is named under "Bars drawn without shading", page only, like STOPPED. No derived Stop: that would be a new number
   on the slide and amend ruling 24.
5. **Debt B (operator: pivot 1969–2068).** Rules:
   - +century only for a token of exactly two digits;
   - every two-digit year in every spelling: 00–68 → 20xx, 69–99 → 19xx. **'3/1/75' changes from 2075 to 1975.**
     This rides into POLARIS² (shared `parse_date`) and the typed data date: the ADR names it;
   - `mdy` prints four digits for a year outside 2000–2099;
   - a page notice names list rows with a year before 1000. They are kept legal (ADR-0570), not refused.
6. **Version 2.7.0.** ADR-0578. ADR-0577 §11 gets an amendment block recording the PASS (in build 2's ADR commit, so
   #763 does not restart its 42-min CI).

## Item 10 (Excel only) — what the reader proved, and the rule
- Excel ALREADY carries the added fields: Timeline columns, and Prior/Current pairs on Compare.
- Exactly one producer paints them on bars: `extras_text` (`reports/onepager.py:3388`), called at `onepager.py:4303` and
  `onepager_compare.py:2043-2047`. PPTX, PDF and the preview all paint that one layout.
- Probe: with that call blanked, no value reaches the slide. Restore from pptx/pdf/xlsx still returns the fields (the
  record is unchanged): 250 record tests stay green.
- **Rule:**
  - added fields leave every bar label: slide, PDF AND preview (one layout, so the preview stays an honest preview);
  - they stay in the DATA drawer and the Excel export;
  - record format 4 is unchanged (restore keeps them; 2.5/2.6 exports restore);
  - cap stays 6 (operator);
  - the UI words change: "Add an Excel column"; help "added as columns to the Excel export".
- This settles ADR-0575 q3: the day suffix lives in headings only.
- **Cost:** ~35 test ids change (about 12 files). Two rules govern that:
  - the LAW-1 "an unselected field never leaks" halves are KEPT and moved to the Excel/DATA tables;
  - K-slide witnesses that collapse to one slide (`…-6-extras`, `…-2-extras`, `schedule-compare-120-tasks`) are
    re-pointed to cases that still page, never deleted;
  - the deck census pins move (timeline 12→17, compare 1→2) and are re-recorded once with the classified diff.
- **With item 9:** an extras column is keyed by field id across files. A key headed differently in two files gets a
  heading naming both (reuse `differently_headed`).

## Stages, order, and the early test build
- **Step 0 (on approval):** squash-merge #763. Its CI is already 25/25 green and it is mergeable. Then branch
  `claude/lodestar-2-7-build2-<ts>` from the new `main`, as ONE long-running build PR (merge commits only).
- **QC-3 premises on the pristine tree:** every premise above marked NOT RUN gets run first:
  - P7 (a restored Compare has no schedule);
  - P8 (.mpp vs .xml through intake);
  - P-C (the one-file key population over the suite);
  - P-K (the memory bound with parts);
  - the 2.6.0 pptx/pdf/xlsx carriers restore.
  - Any premise that falls is recorded and the plan revised before code.
- **Stage 1 — builders in parallel worktrees (Opus high, at most 2 at a time):**
  - B1: item 2 + the LevelingDelay read;
  - B2: item 10 + debts A and B.
  - Then one integrator re-pins byte pins ONCE on the merged tree, proven by the build-1 classified-diff method. Every
    PPTX/PDF pin must stay put for item 2 (a negative check).
- **TEST BUILD 1 → operator, early:** `LODESTAR-2.7.0-test1.zip` (`mk_test_build.sh`, label "2.7.0 TEST1 <date>
  <sha7>"). It carries items 2 and 10, debts A/B, and build 1's untested F1 fix, plus a short checklist and the known
  issues. The tree sha it covers is recorded.
- **Stage 2 — builder B3: item 9** (the largest: ~11 files, format 5). Then the integrator.
- **TEST BUILD 2 → operator** (`2.7.0-test2`): the full build-2 candidate.
- **ONE verifier** on the frozen stage-2 tree:
  - Fable if the operator confirms headroom, else Opus. Recorded as a deviation, as ADR-0577 §2 did.
  - It gets a known-issues list and a stopping rule written beforehand: one loop of verify, fix, re-verify.
  - It attacks item 2's numbers first (LAW 2).
- Then CI on the head (~42 min), the operator's PASS on test2, ADR-0578 and the state docs (session-close), and the
  lead's squash-merge.

## The plan attacked (QC-3) — how it fails, and what is changed for it
1. **Item 2's RULE has no direct oracle** (only its per-link arithmetic is SSI-checked).
   → Your MS Project Task Path check on ~10 tasks is requested (below). Until it arrives, the ADR and README say
   UNVERIFIED in plain words. Population counts are pinned so any drift in the rule goes red.
2. **Item 9 is ~60 % of the build and could stall the whole release.**
   → It is stage 2, AFTER test build 1 ships items 2/10/debts. If item 9 fails its verifier loop, the lead proposes
   splitting it into its own PR rather than holding 2.7.0.
3. **Item 10 silently weakens LAW-1 and deck-paging coverage.** About 35 test ids change.
   → ADR-0564's anti-weakening check applies: no assert deleted without a lead note, the unselected-leak guards are
   moved and proven red by mutation, and witnesses are re-pointed.
4. **Byte-pin churn hides an unintended change.**
   → Pins are re-recorded ONCE on the merged tree, with the build-1 classified diff (0 unclassified).
   → Item 2 must move NO PPTX/PDF pin, and a one-file Timeline must move NO pin for item 9. Both are negative checks.
5. **The debt-B pivot changes readings in POLARIS² too** (`parse_date` is shared), and '75' typed as a data date.
   → A parse table over every spelling × {0002, 0026, 0069, 0075, 0099, 0100, 0999, 68, 69, 75} is pinned.
   → The ADR's "POLARIS² behaviour changes" section names it. The F1 typed-year bound (< 1000) is re-tested beside it.
6. **Fable's headroom is unknown** (no `rate_limit_info`).
   → Item 2's numbers get Fable as the one verifier if you confirm room. Otherwise Opus, recorded as a deviation (as
   ADR-0577 §2 did).
7. **The container restarts and loses scratch** (it happened during planning).
   → Every stage is committed and pushed before its verifier. Long suites run in the background with results on disk,
   each call under 4.5 min.
8. **Browser tests can't be fully run here** (the venv lacks playwright).
   → CI's `browser` job is the witness. Where possible the lead installs playwright against the preinstalled Chromium
   and runs them locally first.
9. **The operator's PASS covers a different tree than the one merged** (it happened in build 1).
   → Each test build records its exact tree sha. Test 2 is cut from the frozen verified head, so the PASS covers what
   merges, plus build 1's F1 fix.
10. **Item 9's restore format 5 locks out 2.6** for multi-file exports.
    → It is written ONLY for 2+ files. 2.6's refusal by name is pinned against the real 2.6.0 pyz. One-file exports stay
    format 4.

## Verification (QC-1 / QC-3)
- **Item 2:**
  - The refactored per-link function must leave `tests/reports/test_schedule_slack.py` byte-identical. Proven red on a
    deliberately broken refactor.
  - The SSI per-link identity is a test (Hard_File goldens 99/99, LTF).
  - Hand cases on TP4 v1–v5 cover every reason class.
  - Population counts on LTF→LTF2 and the Hard_File chain are pinned.
  - Mutants, each red by name: threshold, moved-test, link-type endpoint, the started-task rule.
- **Item 9:**
  - Each part equals the single-file Timeline of that file.
  - Merged keys are distinct per (file, UID), with the duplicate-name case.
  - The Schedule column per row equals its file.
  - The 2.6.0-archive exports restore identically on all four carriers.
  - The one-file Timeline is byte-identical on every export (classified diff: 0 unclassified).
  - Format 5 round-trips; 2.6.0 refuses it by name.
  - Memory bound and undo/redo with N parts.
- **Debts:**
  - TP1 shows the new notice for 14/21/22 (red with the reason removed).
  - A parse table over every spelling × {0002, 0026, 0099, 0100, 0999, 75, 69} is pinned.
- **Every commit:** statics, the touched tests, pyz rebuilt + lockstep, py310 job. **Each stage join:** the whole suite
  in background chunks.
- `render-verify` covers the drawer, the notices and the source line in all four themes.

## What I need from you (Papicito), and when
1. **Now:** approve or amend this plan (your 4 rulings are already in it).
2. **Now:** look at your Claude usage page and tell me Fable 5.2's weekly percentage. `get_session` didn't show it.
3. **Optional, but it is the only real oracle for item 2:** on a non-CUI pair you have (Hard_File.mpp → Hard_File_updated.mpp),
   open MS Project's Task Path "Driving Predecessors" (or Task Inspector) for ~10 slipped tasks and send me the UIDs.
   Without it, item 2's RULE is UNVERIFIED (its arithmetic is SSI-checked).
4. **When I post TEST BUILD 1** (after stage 1): unzip, run, and work the checklist. Reply PASS / FAIL + what you saw.
5. **When I post TEST BUILD 2:** same. Your PASS on test2 is the merge gate.
6. **After the merge:** close this session and start build 3 in a new session (model/effort named in the handoff).

## QC-3 premise results (run 2026-12-20 on pristine abc21c37) — what fell and what replaced it
- SURVIVED:
  - P7 (a restored Compare holds no schedule or links; item 2 says "needs the files again");
  - P8 (.mpp and .xml give identical links in 9 pairs; NOT independent of MPXJ, and no elapsed/percent lag pair exists);
  - P12 (`via` lifted: 2,637 file×target pairs identical, mutant differs on 425, suite 127 passed / 28 red on mutant);
  - P-C (one-part keys unchanged; never run item_keys over the concatenation);
  - P-E2 (2.6.0 exports restore identically on all 6 carriers; with a typed data date, status_date is None by design,
    so the oracle covers both states);
  - P10 (Compare extras sit only in label text + record);
  - P14 (a 2nd upload REPLACES today; ~4 writers and ~45 readers of st.onepager).
- FELL, P13: LevelingDelay goes NOT into _CATALOGUE (it would add a picker field to 16/29 files and show elapsed as
  working days). It becomes a dedicated SchedTask attribute (minutes + format), used only as item 2's "leveling delay"
  reason. The test uses Project2 UID 34 (201600, format 8).
- FELL, P-K: bound()/_bound look one level deep; parts in a tuple escape MAX_HELD (7 held). Item 9 must flatten nested
  part tuples in slots, captures and cache keys. A Timeline holds at most 6 schedules, the 7th refused by name. A G36
  test goes red first.
- NEW ruling (key stability): part 0 keeps bare keys. Parts added later get a stable ordinal prefix assigned at add
  time and never renumbered, so links survive adding a file.
- Browser tests: Python playwright 1.63.0 installed and driving /opt/pw-browsers Chromium. Risk 8 is resolved.
- BLOCKED: auto mode's classifier refused the builder Workflow (B2) as "Destructive or Unwanted Actions". The
  operator's approval is needed.
