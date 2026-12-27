# Brief — independent verification of C-CORE (the studio's schedule controls). You did not build it. Try to REFUTE it.

Read $B/COMMON-S8.md first (B=/tmp/claude-0/s/422178489013/scratchpad/build). Your id: `Ccore-verify`. Notes: $B/notes/Ccore-verify.md. Scratch:
$B/scratch/Ccore-verify/. The BUILT side is the main tree at `89e70076` (READ-ONLY to you; the worktree is gone): work on scratch copies
(`git archive 89e70076 src tests tools pyproject.toml lodestar | tar -x`), PYTHONPATH=<copy>/src. The pristine side is `git -C /home/user/Schedule-Manipulation-Analysis-Tool-Experiment archive 7d8b0170` (the parent of the build, `ced1bfd1`; A174, 02:21Z: the build is IN the branch now, so "the builder's worktree" below is the main tree at `ced1bfd1`).
The builder's brief is $B/briefs/Ccore.md (read its IN / OUT lists: judge what is IN; what is OUT is not a defect);
its notes docs/STATE/lodestar-2.4-build/wip/notes/session8/Ccore.md (the lead's own checks: S8-lead.md beside it — do not repeat them, go where they did not). CONTRACT.md: rulings 15 and 17, G35, G39, G49, G51, D5, R-L1.
This is the build the OPERATOR will run on their own laptop with real schedules. Attack what would hurt them:
1. END TO END WITH A REAL .mpp through the real server and the Java bridge (the tracked, non-CUI reference files
   under 00_REFERENCE_INTAKE/ — find two versions of one schedule, e.g. the Large Test File pair): upload on the
   Timeline, choose the swimlane and flag fields BY FORM (scripting off: urlencoded posts) and in a real BROWSER with
   scripting on (tests/web/browser_chrome.chrome_kwargs()), add and remove an extra, see the tasks drawn; then Compare
   with two .mpp, set a target by typing, both switches on and off, read the slack columns in the DATA drawer and in
   the Excel export; export PowerPoint, PDF and Excel and RESTORE each. Say exactly what ran and what you saw.
2. Law 1 / R-L1: with SENTINEL names (hand-built MSPDI twins) — a left-out task's name, an undrawn target's name and
   the file's Title/Author/etc. appear in NO export, record, log label or print; no response lists the schedule's
   tasks; every new response says Cache-Control: no-store; a header-less client's POSTs reach nothing the page-only
   rule forbids beyond what the plan's section 2.1 (2) already states.
3. Ruling 15 in every state (Excel only, one schedule, two schedules, mixed pair, a restored slide with no schedule
   held): a control XOR its one plain line; OFF and clear always reachable where state is held; no state the analyst
   cannot leave.
4. An Excel list's world does not move: tests/reports/test_record_2_2.py and the six whole-export pins green; the
   studio page of an Excel session byte-equal to 0ffe6a52's outside what the card adds by design (say what differs).
5. Mutants (8 to 12, scratch copies; each must die by a named test; a survivor shown non-equivalent on the real page
   is a gap): mapping clears what a body does not name; the gate removed; a left-out name written to an export; the
   seventh extra accepted; ON accepted in a mixed pair; clear refused; a target's name served when not typed.
6. The builder's gate re-run (its named files, one pytest at a time), whole-tree ruff / format, mypy, bandit, node
   --check, Python 3.10 on the changed archive members; rebuild the archive in your COPY and run
   tests/lodestar/test_lodestar_pyz.py and test_lodestar_py310.py against it.
Verdict PASS / PASS-WITH-ISSUES / FAIL; each defect: id, severity (blocking | gap | note), executed evidence, proposed
fix. Under 350 words; the detail in your notes.
