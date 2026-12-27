# Kickoff for the next LODESTAR lead (A197): LODESTAR 2.11.0, moving tasks by hand

Written by lead A196 at 2.10.0's close (2026-12-26). Paste the block into a new session: repo polittdj/Schedule-Manipulation-Analysis-Tool-Experiment, model Opus 5.6, effort extra high, Ultracode on.

---
You are LODESTAR lead A197. Build LODESTAR 2.11.0. Address me as Papicito, in the voice my profile asks for. Run the session-token-guardian meter first.
Read docs/STATE/HANDOFF.md, docs/adr/0583-*.md, docs/STATE/lodestar-2.4-build/wip/notes/session27/NEXT-LEAD-PROMPT.md and docs/STATE/lodestar-2.4-build/wip/notes/session23/PART-G-ONEPAGER-REQUESTS.md.
First, read main's own CI run for the 2.10.0 merge and tell me if anything is red.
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
- Records: format 9 is the newest. A place that must survive Restore probably needs 10; run released 2.10.0 and 2.9.0 on it before deciding.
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

## First, before any plan: one untrue sentence in the program (found 2026-12-26 while the manual was checked)
With a date window set, the note under the slide says that the tasks outside it "are left off the slide, the PowerPoint, DATA and the Excel export". The exported files still hold them: the PowerPoint and the PDF in their hidden record, the Excel file on its open "(restore)" sheets and its Notes. Somebody could send a file and believe that those tasks are not in it.
Correct the sentence, on both pages, with a witness (as R-A195-35 did for Hide % complete). The manual's chapters 7 and 18 already warn of it. Smaller, in the same change: `LODESTAR.bat` takes the Microsoft Store's stand-in for a real Python; the Restore box says that the marking comes back, though an Unclassified file leaves a CUI session CUI.
- `main`'s own runs for the 2.10.0 merge (0d1d7895): 27 of 27 green, 2026-12-26.
- The release kit (zip, install guide, manual): `python tools/lodestar/build_kit.py`; the sources are `lodestar/INSTALL.md` and `lodestar/MANUAL.md`. A new version changes both and builds the kit again.

## Backlog (ADR-0583 §9 has the list)
V3-1; the demo's late preview; the Date window box's unsent dates; messages that go after 4.2 s; a lone surrogate to `/api/*`; a format 9 line written twice; three keyboard points (Ctrl+Z after Enter in the Timescale box, focus after Hide, Escape in a box opened from a menu); ADR-0582's V2-7 and very long list; ADR-0581's list; finish variance (ruling 16, its own build).

## Environment steps that worked
- `python -c "import fastapi, playwright, schedule_forensics"`; if it fails: `pip install -e ".[dev,browser]" build`. A worktree runs with `PYTHONPATH=<tree>/src`.
- `uv python install 3.10`. Hand-written probes: `executable_path='/opt/pw-browsers/chromium'`; do not run `playwright install`. `soffice --headless --convert-to pdf` and `pdftoppm` are in the container.
- Known reds here that CI does not have: two `pdfdetach` tests, two in `tests/web/test_onepager_caption_browser.py`. The installer lockstep test is red until the installers are rebuilt.
- At most 4 processes at once; long suites in the background with output on disk.
- One builder at a time, a blind verifier on a frozen clone beside it, and the lead's proof after each stage: `session27/prove/run.sh.txt` (layouts, shapes, letters, painted page; it names every difference; `DIFF=--no-rules` before it, because its letter rules are older than 2.10.0's last ones) or `session26/lead-byte-check.py.txt` (bytes). Make the OLD side again from the new `main`.
- A test zip: `session27/mkzip.sh.txt` as the model (it needs `session24`'s zip unpacked for the `.jar` files), and drive it through the operator's own checklist before the hand-over.
- Red CI jobs of a commit, with their failed tests: `session26/tools/ci-reds.sh.txt SHA` (change its `cd` line first).
- Installers last: `session22/NEXT-LEAD-PROMPT.md`, Part A step 5; `rm -rf build dist` first.

## What bit
- Look at every swimlane colour, not at two: the operator saw the uneven tone the lead's pictures missed.
- A premise inside a ruling is a claim; run it.
- A flaw "as in the last version" is still a flaw when it can change a date on the slide.
- Fable goes before the operator's last test, not after it: then one test is enough.
