# LODESTAR 2.8.1: White and Grey backgrounds, "Pushed by / Why" on the slide, the marking switch always in view
Lead A192 · branch `claude/wonderful-dijkstra-xfh7pf` · one draft PR · ships 2.8.1, package 1.0.325, ADR-0581

## Context
2.8.0 is on `main` (`932d0e8e`, #766). You asked for three things next. The Marco rename (Part E) and the .exe (Part F) are NOT in this build.

**What you will do:** (1) approve this plan, (2) pick from the pictures, (3) test one build and say PASS or FAIL per line.

## Main's own CI for 932d0e8e: red, but not because of the code
- 23 jobs passed, 1 was cancelled, and `check` was skipped because of it. The installer-smoke run passed.
- The cancelled job is `lodestar on Python 3.10 (macos-latest)`. GitHub never gave it a machine ("not acquired by Runner", 0 steps ran).
- The same commit's pull request run was green. Your standing OK (2026-12-04) covers one re-run: that is step 0.

## What I assumed, and what broke (QC-3, tested on the untouched 2.8.0)
| Assumption | Result | Change to the plan |
|---|---|---|
| The new options fit in record format 6 (the hand-off said so) | FELL: 2.8.0 drops an unknown background without a word | format 7, written only when a new option is used; 2.8.0 refuses it by name |
| Grey can use the normal 16 % band strength | FELL: it looks like the Steel and Purple bands | a true neutral grey, `E2E2E2` (recommended) or `DDDDDD` (stronger) |
| Bars stay readable on White and Grey | HOLDS for solid bars (Gold on Grey relies on its white outline, as today). FELL in part: finished parts of Orange, Gold and Teal, and a Gold ghost, are under 3:1 already and slightly worse on Grey | shown in the pictures, disclosed |
| "White" can be white in every view | FELL: the dark views use light text | real white in Bright, print, PowerPoint and PDF; in the dark views White is the slide's own ground and Grey is a faint step |
| Two white swimlanes stay apart in the exports | FELL: only a near-white 2-pt gap | a hairline under a White lane that meets another White lane or the end |
| The band is the only tinted surface | FELL: Compare's CHANGE SUMMARY box is tinted too | the box follows the swimlane's background |
| "Pushed by / Why" fits the CHANGE SUMMARY box | FELL on big files: on one pair the changes left to "+N more" go from 55 to 90 | full reason where it fits, else a short one; "+N more" stays exact |
| Cutting a reason at the ":" makes a good short one | FELL: it drops the constraint's type, your own example | one short form per reason, from the sentence's own words |
| The cached slide knows when the schedules are gone | FELL: it could show a stale answer | the cache key includes the switch and whether both files are held |
| "Shrink the command box first" fixes the header | FELL: at 960 px the switch is still 47 px out | shrink, then drop the tagline, then wrap |

## Design
**A. Backgrounds**
- Format ▸ *Swimlane colours and backgrounds…*: one more list per swimlane (Swimlane's own tint / White / Grey). It covers the whole lane:
  chart, name block and Compare's summary box. The bars and the 3-pt edge keep the swimlane's colour.
- State `onepager_lane_grounds`, keyed by `colour_key`, resolved from the same `keys` list as `colours` in `reports/onepager.py` and
  `reports/onepager_compare.py`. New `Lane.ground = ""`, named in `ADDED_2_8_1_LANES` and stripped at its default in `layout_json` AND
  `compare_layout_json`. No pinned digest is changed.
- Painters: `reports/pptx.py` (both lane loops and the summary box), `reports/pdf.py`, `lodestar_slide.js`. Colours only as tokens in
  `lodestar_tokens.css` (five blocks). `.lss-band` and `.lss-namebg` stay untouched, so the month lines still show on the page.
- "Default" clears both choices. *Clear* keeps them, as it keeps colours today. A restore puts back the slide's own.

**B. Pushed by / Why (Compare only, OFF by default)**
- Format ▸ *Show "Pushed by / Why"*. A slipped task's own line in the CHANGE SUMMARY gains `pushed by 412, 418 (logic added)`, or the
  reason. Unique IDs only, never a predecessor's name (LAW 1, G49).
- It reuses `push_cells` and `schedule_push.reason_sentence`, plus one short-form function beside them. One function composes the line for
  the worst slip and the list. The value goes through all four builder signatures, so the one-page trial agrees with the deck.
- With a list, or a restored slide that no longer holds its two schedules, the boxes stay as they are and one note says why.

**C. Header (CSS only).** The marking switch, Undo, Redo and Quit are in view from 360 to 1,440 px, for both markings, with scripting on and
off. `.ls-pane`'s height limit allows for the wrapped header, so no pane runs under a marking bar.

**D. Record format 7**
- One predicate replaces the five `== EXTENDED_FORMAT` tests in `reports/session_payload.py`. The format is computed ONCE, after every key is
  in, by a helper shared with the Title's writer in `web/onepager_actions.py`.
- `push` is written only for a Compare of two schedules with the switch on. A restored Compare sets the switch to what its file says.
- Sessions, snapshots and undo: `lodestar/server.py`, `web/state.py`, `web/onepager_common.py`, `web/lodestar_history.py`.

## Steps
0. **Housekeeping.** Re-run the one cancelled CI job, once. Delete `--1.ppm`, a stray 25 MB file one of my plan attackers left in the repo
   folder by accident (untracked, never committed). `pip install -e ".[dev,browser]"`.
1. **PICTURES, then I stop.** Drawn from a scratch copy by the real painters: White and Grey on the Timeline and on Compare, both grey
   strengths, Bright, one dark view and the PDF, with a finished Gold bar and a Gold ghost. Also "Pushed by / Why" on beside off. **You
   choose; nothing is built before that.**
2. **Builder 1** (Opus, high): A, C and D. Every new test is seen red first.
3. **Builder 2** (Opus, high), on builder 1's tree: B. One builder at a time, because they share files.
4. **Byte proof.** With the program name held equal, every export of the 761-case population is identical to 2.8.0's, for a default session
   and for 2.8.0's own colours and hand items, in LODESTAR and POLARIS². The checker must catch planted changes.
5. **Verifier: Fable 5.2, effort high** (you reported under 60 %), on the frozen tree. Verify, fix, then Fable re-verifies the fixes and
   the LAW 1 mutants. ADR-0564 asks for a second verifier on a LAW 1 stage; you asked for Fable as THE verifier, so ADR-0581 records that.
   - Stopping rule: a finding on a tracked file or a LAW 1 guard reopens the stage. One seen only on made-up inputs is fixed if cheap,
     else disclosed. A fix that changes behaviour beyond its defect comes back to me as STOP (`lead_ruling_needed`).
6. **Test build** with simple steps and a checklist. **Your PASS on every line is the merge gate.**
7. **Close-out.** ADR-0581, README (changes and limits), USER-GUIDE, DESIGN-SYSTEM §7c, HANDOFF, SESSION-LOG, LESSONS,
   NEXT-SESSION-PROMPT, versions, the pyz, then the wheel and nine installers LAST. CI green on the final head, then I squash-merge.

## How this can still fail, and the guard
- **You dislike the greys:** the pictures come before any code.
- **"On" crowds out other changes on a big slide:** "+N more" is always exact, the change log and Excel hold everything, and you see it first.
- **A default slide changes by accident:** step 4, on the whole population.
- **A White, coloured or hand-item slide restores wrong:** format 7 is tested over bases 1, 2, 4 and 5 through PowerPoint, PDF, Excel and a
  stripped deck, and 2.8.0's own files must still open.
- **The session dies mid-build:** each agent keeps notes on disk and work is pushed to the draft PR early.

## Verification
- Statics on each commit: `ruff check .`, `ruff format --check .`, `mypy src/`, `bandit -q -r src`, `node --check`, `build_lodestar.py --check`.
- Tests: White and Grey read back out of the PowerPoint, PDF and page pixels; the switch at 360 to 1,440 px in Chromium;
  `test_lodestar_pushed_by.py` keeps its "off" test and gains an "on" twin; the undo and re-drop sequence that exposed the stale cache.
- The full suite runs once per stage, in CI or in background chunks. The test build is smoke-tested on Python 3.10 before you get it.

## Limits to disclose
- 2.8.0 cannot open a slide that uses the new options, and drops them silently from a PowerPoint that lost its hidden record.
- A restored Compare needs its two schedules loaded again to show "Pushed by / Why".
- In the dark views Grey is faint: a stronger one would hide bars.
- UNVERIFIED until your test: real PowerPoint, Edge, and how a projector shows the light grey.
