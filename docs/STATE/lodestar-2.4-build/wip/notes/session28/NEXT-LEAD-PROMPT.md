# Kickoff for the next LODESTAR lead (A198): LODESTAR 2.11.0, moving tasks by hand

Written by lead A197 at 2.10.1's close (2026-12-27); the body is lead A196's, the untrue sentence it opened with is shipped as 2.10.1 (ADR-0584). Paste the block into a new session: repo polittdj/Schedule-Manipulation-Analysis-Tool-Experiment, model Opus 5.6, effort extra high, Ultracode on.

> **Status, 2026-12-28 (ADR-0597):** LODESTAR is **Marco 3.0.0** now, the rename (Part E) is done, and this build is **Marco 3.1.0**. Read "LODESTAR" below as Marco, `lodestar/LODESTAR.pyz` as `marco/Marco.pyz`, and 2.10.1 as 3.0.0.

---
You are LODESTAR lead A198. Build LODESTAR 2.11.0. Address me as Papicito, in the voice my profile asks for. Run the session-token-guardian meter first.
Read docs/STATE/HANDOFF.md, docs/adr/0583-*.md, docs/STATE/lodestar-2.4-build/wip/notes/session28/NEXT-LEAD-PROMPT.md and docs/STATE/lodestar-2.4-build/wip/notes/session23/PART-G-ONEPAGER-REQUESTS.md.
First, read main's own CI run for the 2.10.1 merge and tell me if anything is red.
Scope of 2.11.0: moving tasks by hand on the One-Pager, then tidy-up (item 4 of my six requests). Not in scope: the Marco rename, the .exe.
START IN PLAN MODE. Attack your own plan, then show me pictures before you write code. Use Fable 5.2, effort high, as the last verifier; ask me for its weekly % first.
---

## The request, verbatim (session23/PART-G-ONEPAGER-REQUESTS.md, item 4; 2026-12-22)
> Even when adding multiple schedules to a OnePager, I want to be able to move tasks around on the One Pager manually and then hit a button perhaps and have it keep the swimlane location where I have placed it and respace, recolor, and align the task with the timeline correctly again so that all the formatting is correct.

The operator, with the six: "I want you to add to memory that I want to change when the time is right. You decide when." Lead A192's order: 2.11.0 is "move by hand + 'Tidy up'".

## Open points to settle in plan mode, one yes or no each, with pictures
These are the leads' readings, not the operator's words.
- A hand-placed task against the waterfall order. Proposal: the hand wins, the rest flows round it.
- May a move change a task's SWIMLANE, or only its row?
- **LAW 2:** a move never changes a drawn date. Dragged sideways, a bar returns to its file's dates.
- Is "Tidy up" one button that keeps the hand's places, and is there a way back to the automatic layout?

## What the code holds today (read by A196's drafter, NOT attacked; verify before you plan on it)
- Order and rows: `reports/onepager.py` `waterfall`, `take_row`, `paginate`. A flagged summary stands directly above the first of its own tasks (the operator refused "below": "4. no"). A long list may put two on a row. A list too long for one slide is a deck, so a hand place must say which slide it means.
- Lines: `lane_dividers`. Timeline rows: `reports/onepager_tiers.py`, a pass over the finished pages.
- State and Undo: `web/lodestar_history.py` `CONTENT`; a new choice must be in it. One that moves a bar must also be in the layout cache keys (`web/onepager.py`, `web/onepager_compare.py`). The timeline rows are not in them: they are a pass over the cached slide (R-A195-30).
- Records: format 9 is the newest. A place that must survive Restore probably needs 10; run released 2.10.1 and 2.9.0 on it before deciding.
- Several schedules on one Timeline: `Unique ID` repeats across files (ADR-0578), so a place must be kept by more than the Unique ID.
- Hand items (2.8, record key `manual`) are a different thing: added, not moved.
- Questions nobody has asked yet: does Compare get moving too; what a move does after the list is loaded again with a task gone or new.

## What the operator has shown about how to work (from the memory notes of this repository)
- Questions: in plain chat, numbered, yes or no, each with the default you will act on. A four-question tap dialog was dismissed; a lettered choice got "YES" with no letter.
- Say first what THEY must do, usually "Nothing", in words a 13-year-old can follow. Say when to close the session, and the model, effort and text for the next one.
- Test builds: hand over by a download command with the hash; ask for a screenshot of the version line before you count a PASS; do not offer a bare PASS as the first reply button; ask PASS or FAIL per line.
- Their lists: swimlane field Text4, include flag Flag13, on Large Test File. The project's copy lacks both.
- A real schedule must not come into the chat. The file in test 1's screenshot was a test file, they say.
- The lead reviews and squash-merges; CI green on a head up to date with `main` first.

## Then
Part E (Marco) and Part F (the .exe, last): `session22/NEXT-LEAD-PROMPT.md`, whole. Both start in plan mode.

## Backlog (ADR-0583 §9 has the list)
First of it, one sentence (R-A197-4): the note "N risk(s) dated outside the window are left off the slide:" does not say that an exported file still holds them; it does. Ask the operator for the yes, then do it as 2.10.1 did the tasks' note.
V3-1; the demo's late preview; the Date window box's unsent dates; messages that go after 4.2 s; a lone surrogate to `/api/*`; a format 9 line written twice; three keyboard points (Ctrl+Z after Enter in the Timescale box, focus after Hide, Escape in a box opened from a menu); ADR-0582's V2-7 and very long list; ADR-0581's list; finish variance (ruling 16, its own build).

## Environment steps that worked
- `python -c "import fastapi, playwright, schedule_forensics"`; if it fails: `pip install -e ".[dev,browser]" build`. A worktree runs with `PYTHONPATH=<tree>/src`.
- `uv python install 3.10`. Hand-written probes: `executable_path='/opt/pw-browsers/chromium'`; do not run `playwright install`. `soffice --headless --convert-to pdf` and `pdftoppm` are in the container.
- Known reds here that CI does not have: two `pdfdetach` tests, two in `tests/web/test_onepager_caption_browser.py`. The installer lockstep test is red until the installers are rebuilt.
- At most 4 processes at once; long suites in the background with output on disk.
- One builder at a time, a blind verifier on a frozen clone beside it, and the lead's proof after each stage: `session27/prove/run.sh.txt` (layouts, shapes, letters, painted page; it names every difference; `DIFF=--no-rules` before it, because its letter rules are older than 2.10.0's last ones) or `session26/lead-byte-check.py.txt` (bytes). Make the OLD side again from the new `main` (three processes: under 5 minutes). Where a page's words are meant to change, use `session28/prove/undo.py.txt` after it: it puts the old words back and compares all.
- A test zip: `session27/mkzip.sh.txt` as the model (it needs `session24`'s zip unpacked for the `.jar` files), and drive it through the operator's own checklist before the hand-over.
- A release: `python tools/lodestar/build_kit.py --out DIR` makes the zip and both PDFs; a new version needs its day in `DAYS`, and INSTALL.md and MANUAL.md. Pictures of the manual that show a changed page are taken again.
- A Windows shell in the container, and its lies: `session28/LEAD-A197-LOG.md`.
- Red CI jobs of a commit, with their failed tests: `session26/tools/ci-reds.sh.txt SHA` (change its `cd` line first).
- Installers last: `session22/NEXT-LEAD-PROMPT.md`, Part A step 5; `rm -rf build dist` first.

## What bit
- Look at every swimlane colour, not at two: the operator saw the uneven tone the lead's pictures missed.
- A premise inside a ruling is a claim; run it.
- A flaw "as in the last version" is still a flaw when it can change a date on the slide.
- Fable goes before the operator's last test, not after it: then one test is enough.
