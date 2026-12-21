> **Status, 2026-12-21 (lead A191):** Parts A0, A and C are DONE in LODESTAR 2.8.0 (ADR-0580, PR #766). The next lead starts at **Part B**, with
> **Part D** and the section "Added by A191 for 2.8.1", as LODESTAR 2.8.1; then Part E, then Part F, each a build of its own.

# Kickoff for the next LODESTAR lead (A191): close out 2.8.0, then White/Grey (2.8.1)

Written by lead A190 on 2026-12-21. The operator's weekly usage was at 94 %, so this session stopped before the close-out.
**The operator's weekly limit reset early (2026-12-21): start now.** Lead on Opus (5.6 if offered, else 5.5), effort high; Part A0's verifier on Fable 5.2. Start in plan mode for part B only.

Paste this into a new session (repo polittdj/Schedule-Manipulation-Analysis-Tool-Experiment, NOT polittdj/LodeStar):

---
You are LODESTAR lead A191. Build 3 of 3 (LODESTAR 2.8.0) is BUILT and the operator PASSED test build 2 (11/11). Your job
is the close-out of PR #766 (branch `claude/peaceful-pascal-8282le`), then a small follow-up for White and Grey swimlane
colours. Address the operator as Papicito, in the voice their profile asks for. State a role first. Mark anything
UNVERIFIED. Give copy-paste commands one step at a time. Run the session-token-guardian meter first.

## Read first (whole)
- `docs/STATE/lodestar-2.4-build/wip/notes/session22/PLAN-A190.md`, including the rulings R-A190-1..3 at its end.
- `TEST-BUILD-2.md` (result block at the end) and `VERIFY-A190-round1.json`, in the same folder.
- `docs/adr/0578-*.md` (the close-out pattern).
- CLAUDE.md.

## Environment first
`python -c "import fastapi, playwright, schedule_forensics"`; if it fails, run `pip install -e ".[dev,browser]"`.

## Checks before you touch the branch
- The branch's remote head is `5c4335f2` or a commit of A190's after it. Read `git ls-remote` and make sure no other
  session pushes.
- `origin/main` is still `290c518`. If not, merge `main` in (merge commits only).
- CI's only red on the build heads is `tests/installer/test_installers.py::test_embedded_wheel_is_in_lockstep_with_the_source_tree`.
  It is red by design until the wheel and installers are rebuilt. The PR comment says so.

## Part A0 (FIRST, added 2026-12-21 after the operator's early weekly reset): the Fable re-verify A190 had to skip
At 94 % usage A190 STOPPED the Opus re-verifier of verifier round 1's fixes (ruling R-A190-3) and ran only its own mutant
check. With the reset, close that gap before Part A, under ADR-0564: the strongest available model verifies.
- Run ONE Fable 5.2 re-verifier (effort high) on the frozen tree `88a683f7`, the tree the operator PASSED.
  - Brief: `VERIFY-A190-round1.json` (V-A190-1..8), ruling R-A190-2, the fix diff `0b210d3c..6a2a02e3` (branch `b3-fix`,
    merged as `88a683f7`).
  - Check each fix as ruled. Re-run the mutants M1, M16 and M15 plus its own. Re-run the LAW 1 guards and the
    default-state export byte pins.
- Stopping rule: as in PLAN-A190 (constructed-only → disclosed; tracked or LAW 1 → reopens).
- If it reopens anything, the fix changes the tested tree, so the operator needs a new test build and a PASS before
  merging.
- Record the result in ADR-0580 in place of R-A190-3's deviation.

## Part A: close out 2.8.0. The operator's PASS covers pyz `88a683f7`; do not change src/
1. **ADR-0580** (LODESTAR 2.8.0, build 3 of 3). Follow ADR-0578's shape.
   - Items 8, 11 and 12, the QC-3 table (PLAN-A190), the decisions and rulings R-A190-1..3.
   - The integrator's proof: 8,006 export pairs identical to 2.7.0 in a default session, 0 unclassified, 32/32 teeth.
   - Verifier round 1's 8 findings and their fixes.
   - **Deviations:** no Fable; Opus verifier; the re-verifier stopped at 94 % and replaced by the lead's mutant re-run
     (M1 1, M16 7, M15 2 red; control 284/284).
   - **Polaris² changes** (B-A-NOTES / B-B-NOTES: shared `reports/` record format 6, `timeline_doc`; no Polaris² export
     moved).
   - **Disclosed limits:**
     - "1 items" (R-42);
     - 2.7.0 drops hand items from a record-stripped 2.8 deck;
     - Timeline only; no lane re-ordering; no hand-item edit;
     - a control character in the slide Title (pre-existing);
     - with scripting off a menu stays open over its pane;
     - headless Chromium only.
   - Also amend ADR-0578 §12: finish variance was NOT a 12-18 request. It is ruling 16, which the operator deferred on
     2026-12-05, and it gets its own build.
2. **Versions:** `VERSION = "2.8.0"` (web/lodestar_shell.py) and pyproject 1.0.324. Run every test that pins either:
   `tests/lodestar/test_lodestar_surface_uid.py`, `test_lodestar_launch.py`, `test_lodestar_pyz.py` (README
   "Version 2.8.0."), and the installer banner tests. Then rebuild the pyz (`python tools/lodestar/build_lodestar.py`).
3. **`lodestar/README.md`.**
   - Add "What changed in 2.8.0" and "Limits of 2.8".
   - Fix "Not in 2.7" (`:491-494`): finish variance is the operator's deferred ruling 16, not a 12-18 request.
   - B2 already rewrote the rail passages.
4. **State docs.**
   - HANDOFF rotation: move the current section to the top of HANDOFF-ARCHIVE as `# (prior)`, write a new one, and correct
     its "finish-variance in build 3" lines.
   - SESSION-LOG, LESSONS-LEARNED Part VIII (dated entries).
   - NEXT-SESSION-PROMPT, whose line ~870 must read "Highest ADR 0580. Version 1.0.324."
   - Run `tests/audit/test_audit_20260923_doc.py` and `tests/test_state_docs.py`.
5. **The wheel and the nine installers, LAST.**
   1. Run `git fetch --depth=6 origin 163d1942030851cae63bbf6cb50e8ed37795bb5a`. Use depth ≥ 6: depth 1 makes a shallow
      boundary.
   2. Run `python -m build --wheel --outdir dist/wheel`.
   3. Run `SF_MPXJ_REF=163d1942030851cae63bbf6cb50e8ed37795bb5a python tools/installer/build_installers.py dist/wheel/schedule_forensics-*.whl`.
6. **Statics and checks:** ruff check ., ruff format --check ., mypy src/, bandit -q -r src, node --check per js,
   build_lodestar --check, tests/web/test_monolith_split_contract.py.
7. **CI:**
   - Draft all state docs in the scratchpad, then push them whole and true on their own. The operator can merge seconds
     after green.
   - Poll `gh run list --workflow ci.yml` and confirm on the head's check-runs that all 27 passed.
8. **Merge.** Mark the PR ready (`gh api repos/{o}/{r}/pulls/766/ccr/ready_for_review -X POST`), squash-merge, and say
   so in one line.
9. **Old branches.**
   - Give the operator the names to delete on the Branches page:
     - `claude/peaceful-pascal-8282le` after the merge;
     - A188's `claude/lodestar-2-7-b3-item9-a188-final`, `claude/lodestar-2-7-b3-item9-wip` and
       `claude/lodestar-2-7-b2-verify-fixes`.
   - Verify with `git ls-remote`.

## Part B: White and Grey swimlane colours (2.8.1). Its own PR from main AFTER #766 merges. Plan mode first.
- The operator's ask (test 2, line 6): "add White as a color for a swimlane as well as Grey."
- **CORRECTED by the operator (2026-12-21, verbatim):** "I am not asking for a white bar. I am asksing for for the option to
  have the background of a swimlane be white." So White, and by the same reading Grey, are swimlane BACKGROUND (band)
  options, NOT bar colours. Read it together with Part C: the operator expects a swimlane's colour to show ACROSS the
  Gantt, behind the bars. Likely design (confirm in plan mode): per swimlane, a background choice (the lane's own tint as
  today, White, or Grey), separate from the bar colour, which stays the lane's colour. Bars must keep ≥3:1 on a white or
  grey band, and the inside-bar ink 4.5:1. Measure it.
- The bar-colour reading below is superseded.
- **Grey** (e.g. a slate near `6B7280`) needs ≥3:1 on every ground and ≥4.5:1 inside ink. Measure it; do not assume.
- **Where it touches:**
  - `reports/pptx.py` `LANE_PALETTE` / `LANE_TONE` (positional defaults must NOT change: append, never insert);
  - `LANE_COLOUR_NAMES`;
  - `lodestar_tokens.css` (`--lane-11/12` per view, plus print);
  - `test_lodestar_lane_tokens.py`, `test_onepager_bar_ink.py`, the lane-colours tests;
  - whether `LANE_COLORS = 10` (the positional cycle) stays 10. It should: White and Grey are choices, not defaults.
- 2.8.0 reading a record that names "White" or "Grey": decide refuse-by-name vs fall back to the default, and pin it.
- Then a test build, the operator's PASS, a small ADR-0581, version 2.8.1 / 1.0.325, and installers last.
---

## Part C: an open operator report (2026-12-21, after test 2's PASS). Diagnose before Part B.
Verbatim: "The swimlane colors don't carry accross the page the way they should into the Gantt Chart."
- A190 asked which page, which view, and whether the page, the PowerPoint or the PDF, with a screenshot. Read their answer.
- Lead's hypothesis (UNVERIFIED): by design since 2.2, a lane's band across the chart is the hue at 7 % (screen
  `.lss-band{fill-opacity:.07}`, export `tint(hue, 0.07)`), while the name block is 16 %. So the colour reads strongly
  at the name and faintly across the Gantt. If that is the complaint, it is a CHANGE (band strength), not a 2.8
  regression. It must keep the inside-bar ink at 4.5:1 and the bars at 3:1 on the band in all four views and in print.
- Before deciding, render test 2's pyz and 2.7.0's on the same file and compare band pixels. If 2.8 differs from 2.7
  (e.g. the item-7 year-shade fix or the new `--lane-N` tokens), it is a regression and blocks nothing already merged
  only if found before the merge: decide with the operator whether 2.8.0 merges first.

## Part D: show "Pushed by / Why" on the slide, PowerPoint and PDF, as an OPTION (2.8.1). Operator "yes", 2026-12-21
- Today (2.7/2.8) Compare's "Pushed by (Unique ID)" and "Why" (`reports/schedule_push.py`, `onepager_compare.PUSH_HEADERS`)
  appear only in the DATA drawer, the Excel export and the change log (ADR-0578), not on the slide, PowerPoint or PDF.
- The operator asked (verbatim question, then "yes") for the OPTION to show which UID(s) caused a task to slip, or the
  reason, e.g. a constraint date changed by hand, on the exported slide. Plan where it goes: likely the CHANGE SUMMARY
  box lines (DESIGN-SYSTEM §7c: "how far an item moved is content of the CHANGE SUMMARY column", never a label beside a
  shape). Also how it pages when the box overflows ("+N more"), and its default (off keeps 2.8 bytes identical).
- It is a switch like the hand-mark: in the Format menu, recorded in format 6, and covered by undo.
- The reason words are the module's own (`REASONS` / phrases), never new prose. Pin the default-off export bytes.
- A restored Compare cannot show pushes (it holds no schedules; ADR-0578 §8 limit 6): the option says so there.

## Part E: rename LODESTAR → "Marco" with the operator's robot logo. Its OWN build, after 2.8.0 and 2.8.1. Plan mode first
- The operator asked (2026-12-21): "change the name of the program from Lodestar to Marco and use the attached image as well
  in the tool". The image is committed beside this file as `marco-logo-operator-2026-12-21.jpg` (1024×1024 JPEG: a robot
  with a compass, a clipboard and the word "Marco").
- **Why it is a build of its own:** the name is load-bearing.
  - `NAME` is the generator written into every export's record ("program") and the Title alt text. Restores of 2.x
    exports must still be read, so decide whether the record keeps "LODESTAR" or both names are accepted. Byte pins move.
  - It is also in the archive's file name (`LODESTAR.pyz`, `LODESTAR.bat`), the Desktop shortcut name, the per-user data
    folder `%LOCALAPPDATA%\LODESTAR` and the shortcut marker. Existing users would keep the old shortcut unless migrated.
  - It is in the page chrome, the launch page, the tour, the README, the USER-GUIDE, DESIGN-SYSTEM §7c, ADRs, and hundreds
    of test pins.
- **Logo:**
  - The favicon and the Desktop icon are built by `desktop_icon.lodestar_ico_bytes` (the compass). Derive .ico, .icns
    and .png from the image at small sizes; check it still reads at 16×16 and 32×32 (it may not).
  - It must be air-gapped (vendored, no remote asset) and it must not cover the CUI marking.
  - Ask the operator where the image came from and whether it may ship in a NASA tool (licence / provenance). The
    lead cannot verify that.
- **Ask first:** whether the name is a trademark-clean choice is the operator's or their organisation's call, not the
  lead's.
- **Added 2026-12-21 (operator, verbatim):** "the image marco logo image that i uploaded should be digitally recreated and have
  some animation added to it as well. Make it high resolution but keep the overall vibe."
  - Recreate it as a clean vector (SVG): high resolution at any size, same character, colours and feel. Do NOT trace the
    JPEG pixel by pixel. Derive the .ico, .icns and .png from the SVG, with a simplified small-size variant for 16/32 px.
  - Animation must follow DESIGN-SYSTEM §7c / LODESTAR rules:
    - CSS or SVG only, vendored, no remote asset, no new runtime dependency;
    - `prefers-reduced-motion` stills it completely;
    - never on the exported slide, the PowerPoint, the PDF or print;
    - never over the CUI marking.
  - Suitable motions: a blink, the compass needle swinging, the pointing arm or antennae bobbing. Put them on the launch
    page and the brand mark, not on the working page where it would distract.
  - Show the operator a rendered preview, still and animated, for approval before wiring it in.


## Part F: one .exe that installs everything (operator, 2026-12-21, during A191). Its OWN build, after Part E. Plan mode first

Verbatim: "I also want the user to be able to install this entire program by just opening a .exe file and the program does
the rest including installing anything else he/she might need on their computer."

- **What exists today (read by A191, 2026-12-21).** No .exe or .msi anywhere in the repo. LODESTAR is a `.pyz` + `.bat` + the
  `mpxj` folder, and the user supplies Python 3.10+ and, for a .mpp, Java 17+. POLARIS² has nine script installers
  (`tools/installer/`), which DOWNLOAD Python (winget) and Java (a portable zip) without admin rights (ADR-0192).
- **Why after Part E:** the installer's file name, install folder, shortcut and uninstall entry all carry the program's name.
  Built before the rename, it is built twice and leaves users with two installed programs.
- **Lead's proposal (to attack in plan mode, not decided):** one offline, per-user installer with NO admin prompt that CARRIES a
  private Python and a private Java runtime beside the program, instead of downloading or installing them system-wide. Same
  air-gap story as today, nothing else on the computer changes, one uninstall entry removes all of it.
- **How it can fail; each needs an answer before the build:**
  - an UNSIGNED .exe meets Windows SmartScreen, and a managed (agency) computer may block it outright. A code-signing
    certificate is the operator's or their organisation's to obtain. Never tell users to switch a protection off;
  - the software-approval rules of the operator's organisation for an .exe that carries Python and Java: UNKNOWN to the lead;
  - the redistribution terms of the bundled Python and Java builds, and MPXJ's: read each licence, ship the notices;
  - bundled runtimes need security updates, so a new release is needed when they are patched;
  - size, and where the built .exe lives (a release asset, not git);
  - it must be built and smoke-tested on Windows (CI has windows-latest): install, start, convert a .mpp, export, uninstall, on a
    machine with no Python and no Java;
  - upgrade from the existing .pyz users: the old Desktop shortcut and `%LOCALAPPDATA%\LODESTAR`.
- **Assumed until the operator says otherwise:** "this entire program" is LODESTAR (Marco), not POLARIS²; Windows only.

## Added by A191 for 2.8.1 (do it with Parts B and D)
- **The marking switch is out of view in a window narrower than about 1,200 px** with scripting on (2.7.0: 1,240; measured 2026-12-21,
  Chromium, 20-px steps); the header does not wrap and the page does not scroll sideways. LAW 1 control: make the header give way
  (shrink the command box first), with a browser test at 960-1,440 px. A 1,366-px laptop at 125 % scaling is 1,093 px wide.
- **Part C is DONE in 2.8.0** (ADR-0580): the band is 16 %, the name block 28 %. Part B's White / Grey backgrounds start from those.
