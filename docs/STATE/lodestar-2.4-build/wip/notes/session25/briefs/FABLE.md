# The last verifier of LODESTAR 2.9.0 (Fable 5.2, effort high), blind. Lead A194, 2026-12-24
**What.** The whole of 2.9.0, `efa90cea` (released 2.8.1) to `85b32b5e` (head): waterfall order, two a row on long lists, flagged summaries above their own tasks, a line between swimlanes, task splits drawn in
pieces with dots, record format 8, restores. LAW 1 and LAW 2 first (CLAUDE.md). The operator passed test build 1, 10 of 10 (its `src/` is this head's; only the version line differs).

**Trees (never edit them; copy one to plant a mutant):** `S/head` = the head, `S/base` = `efa90cea`, S = /tmp/claude-0/s/931942063017/scratchpad. Both have a git index of their own. Run Python with
`PYTHONPATH=<tree>/src` (the editable install points elsewhere; assert `schedule_forensics.__file__` starts with your tree). Write only under `S/fable/` (NOTES.md as you go, probes/, out/), so a restart loses nothing.

**Read, in `S/head/docs/STATE/lodestar-2.4-build/wip/notes/session24/`:** PLAN-A193.md (design rules), LEAD-A193-LOG.md (rulings R-A193-1 to 27 win over the plan), FIX-NOTES.md, then VERIFY-A193-opus1/2/3.json. All of it is
testimony, and so is this brief. Three Opus verifiers judged order, splits, round trips and wording at length. **Spend your time on what they did NOT check**, and on whether what they call "held" was asked in a
way that could have failed. Their own lists, and mine:
1. **LAW 1.** Marking on every page of every export and every printed sheet when a deck has splits, two a row, White or Grey, notices and more than one slide, both markings, Compare too. What newly travels in a file
   (`pieces`, `parents`, `unread`, alt texts, shape names, sheets, the settings row): anything about a task that is NOT selected (a parent that is not selected? a withheld task?), any name, any path? A hostile or
   damaged format-8 record or workbook through every upload door (sizes, types, times, dates out of order, 5,000-piece cap, duplicate keys): refused by name, never a 500, never a hang. Nothing leaves loopback.
2. **LAW 2.** Is any date, piece, stop, shading end, check, label, count or notice drawn that the file does not say? Judge from raw MSPDI/MPXJ, with an oracle of your own, not the tests' helpers. Multi-schedule Timelines,
   Compare with Swap, date windows, hand items beside split tasks, links that end on split bars, milestones and zero-length pieces, elapsed or 24-hour calendars, tasks 100 % done, a Stop inside a gap, year edges.
3. **Three dark views, Bright, and print by eye** (screenshots you look at): dots, line, shaded pieces, ghosts in pieces, focus and hover, narrow windows. The Opus three looked at Bright mostly.
4. **POLARIS2's own One-Pager pages** (`web/onepager.py`, `onepager_compare.py`, static `onepager*.js`): the shared layouts changed under them. Same order, line, no split half-drawn, no error, exports equal to the page.
5. **Python 3.10** (`uv python install 3.10`): the head's `lodestar/LODESTAR.pyz` through its own doors, and `LODESTAR_PYTHON310=... pytest tests/lodestar/test_lodestar_py310.py`.
6. **Native .mpp intake** (Java is here, `tools/mpxj`): files under `00_REFERENCE_INTAKE/` with no committed XML.
7. **Session state:** Undo and Redo, Clear, Swap, Restore then edit, a changed column mapping, removing a schedule, a schedule let go past the held bound: does `pieces`, `parents` or `unread` go stale or leak to another list?
8. **Time.** 2,106 tasks: 7.3 s before, 18.2 s now. Is there an input an operator could really load that hangs the page?
9. **Words.** Every sentence in README "What changed in 2.9.0" and the limits, DESIGN-SYSTEM 7c, and the new notices: true as written? Open and known, do not spend time on them: V3-1 to V3-5, V2-7, `VERSION` still 2.8.1 (close-out).
Your own mutants on load-bearing guards of LAW 1, format 8, and the drawn dates: at least 30, each in a copy.

**Rules.** QC-1: a finding is reported only with a command that shows it, run by you on `S/head`, and compared with `S/base` (is it new in 2.9.0?). Say PRE-EXISTING when it is not new. Try to refute each finding before you
keep it. Commands under 4 minutes; longer ones in the background with output on disk; at most 3 processes at once. Browser probes: Playwright with `executable_path='/opt/pw-browsers/chromium'`. Known reds here that CI does not
have: two `pdfdetach` tests, two in `tests/web/test_onepager_caption_browser.py`; the installer lockstep test is red by design. No network use beyond package installs. Never commit, push or touch the main checkout.
Classes: PRODUCT (false or broken for a user), LAW1, TEETH (a mutant lives), TEXT. For each: does it hold the merge, yes or no, and why. A constructed input no operator could load is TEXT at most: say so.
**Return at most 900 words in all.** Details go in `S/fable/NOTES.md`.
