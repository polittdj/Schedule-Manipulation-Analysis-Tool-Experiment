# Kickoff for the next LODESTAR lead (A193): LODESTAR 2.9.0

Written by lead A192 at 2.8.1's close (2026-12-22). Paste the block into a new session: repo polittdj/Schedule-Manipulation-Analysis-Tool-Experiment, model Opus 5.6, effort high, Ultracode on.

---
You are LODESTAR lead A193. Build LODESTAR 2.9.0. Address me as Papicito, in the voice my profile asks for. Run the session-token-guardian meter first.
Read docs/STATE/HANDOFF.md, docs/adr/0581-*.md and, in docs/STATE/lodestar-2.4-build/wip/notes/session23/, NEXT-LEAD-PROMPT.md and PART-G-ONEPAGER-REQUESTS.md.
First, read main's own CI run for the 2.8.1 merge and tell me if anything is red.
Scope of 2.9.0: tasks in each swimlane in finish order (a waterfall), one line between swimlanes, and task splits drawn. Not in scope: the three-tier timescale (2.10.0),
moving tasks by hand (2.11.0), the Marco rename and the .exe.
Start in plan mode. Attack your own plan, then show me pictures before you build. Use Fable 5.2, effort high, as the verifier; ask me for its weekly % first.
---

## What A192 already knows (read at 932d0e8e; attack it again)
- **Order.** The packer (`reports/onepager.py`, `_rows`; Compare has its own) sorts a swimlane by START, then row, and puts several items on one row where they fit. The operator wants earliest finish to latest
  finish, "so it looks like a waterfall". That reads as finish order AND one item per row. Measure pages and type size on Large Test File, the Hard_File pairs and the operator's kind of file (about 18
  tasks) BEFORE choosing; then one yes/no question with a picture. Decide ties (same finish: earlier start, then row), risks, hand items, the REMOVED rows of Compare, and a swimlane that continues.
- **Line.** One thin dark-grey line between swimlanes, not a box (delegated: "You choose"). 2.8.1's hairline under a White swimlane becomes a case of it. It must show on White, Grey and every tint, in all four views and print.
- **Splits.** `SchedTask.segments` (`reports/schedule_read.py`; ADR-0491, R-80 to R-99) already holds a task's worked segments, held to MPXJ's `getWorkSplits`; only the shading reads it. A stop shorter than a working
  day is not a split there. MS Project draws the pieces joined by dots. Decide the finished part, dates and links on a split bar, Compare's ghost, and whether the record must carry the segments (a restored slide holds no
  schedule: format 8, or say so).
- **All three move every default slide.** 2.8.1's proof ("options off, not one byte moves") is not available: the integrator needs a classified diff as in 2.8.0, and the byte pins move once, by one agent.
- LAW 2: nothing here may change a drawn date.

## What worked and what bit (2.8.1)
- One builder at a time in the main checkout, notes on disk; the verifier on a `git archive` copy of a named commit. A verifier found something every round: budget for two.
- Operator tests: a download command, the hash, the version line in a SCREENSHOT, PASS or FAIL per line. Pictures before building. One yes/no per number.
- Environment first: `pip install -e ".[dev,browser]"` and `pip install build`. For the installers: `git fetch --depth=6 origin 163d1942030851cae63bbf6cb50e8ed37795bb5a`, then as `session22/NEXT-LEAD-PROMPT.md` Part A step 5.
- Known reds in the cloud container that CI does not have: two `pdfdetach` tests, two in `tests/web/test_onepager_caption_browser.py`. The installer lockstep test is red by design until the installers are rebuilt.
- `/home/user/wt/a192-*` were this session's worktrees; they die with its container.
