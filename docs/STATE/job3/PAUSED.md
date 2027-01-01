# Job 3, paused 2027-01-01 02:51Z on the operator's word (weekly limit at 93 %)

Go on only when the operator says so. The plan is `PLAN.md`; all five calls are yes. Extra ruling the same day: the Back-button marking fix goes on EVERY Polaris² page (done here: `marking.js`).

## Pull request 1 (#800, the shared desk) — not merged
- Draft, head `9e538055`, on `claude/gifted-meitner-jtpp1m`, `main` still `836cf021`. At the pause 21 checks green, 2 still running (`floor shard (1/3)`, `browser`), none red.
- Local runs: everything passes but 4 tests that fail the same way on untouched `main` in that container (2 caption tests: its font; 2 `pdfdetach` tests: its crippled poppler).
- **The independent review was STOPPED before it reported.** It has to be done again. Then: all checks green, GO, head up to date with `main` → ready, squash-merge, restart the branch.
- The PR watch and the 02:54Z check-in were switched off.

## Pull request 2 (the swap) — this branch `wip-swap`, 9e538055 + wip commits, NEVER PUSHED
Done: the code (ADR-0612 still to write), 31 + 12 new tests, all old One-Pager tests moved (`tests-a1.md`, `tests-a2.md`, `tests-b1.md`), the guards for the 30 new addresses, the report tests on `LodestarState`, the print tests (CI floor 496 → 506, six modules), unicode-digit fuzz over Marco's forms.
Found and fixed on the way, in both programs: warnings are `role=alert`; the FROM/TO tag was 7.8 px, now 8.5; the tour and the launch screen said every link goes into PowerPoint.

**Half done, in the last commit, NOT run yet:**
1. `lodestar_studio.css`: "Marking: AI Settings" was cut off at 1004-1036 and 1300-1340 px (two `:has(.ls-back)` rules). `lodestar_studio.js`: a key past the last slide is left to the browser (`goPage` returns whether it moved). Run `tests/web/test_onepager_browser.py`, `tests/web/test_onepager_deck_browser.py` and `tests/lodestar/test_lodestar_header_browser.py`.
2. The FOOT bar runs off the window inside Polaris² below about 1,150 px (1100: 55 px, 1024: 131 px; Marco alone: none until 900). Shorten `chip` / `promise` in `marco.program`, or let it wrap. `tools/foot.py.txt` measures it.
3. One E501 in the docstring of `test_cui_marking_every_sheet_browser.py` (line 26).

**To do, in this order**
4. `tests/lodestar/test_lodestar_splits_browser.py` (~337, "POLARIS² never draws a split bar"): reverse by name.
5. Run the two Polaris² print modules (they now use `/wbs/Project5` and `/path` for the old page), then ALL of `tests/lodestar`, `tests/reports`, `tests/guards`, `tests/web`, in parts at once (`tools/chunks.py.txt`, `tools/bg.sh.txt`).
6. Replay the planted faults (`tools/mutants.py.txt`); `back-not-repainted` SURVIVED once, before its test was made stricter: must be red now.
7. Proof Marco 3.1.2 against 3.1.3 (`proof/`): only the intended differences.
8. Marco 3.1.3 (shell VERSION, `marco/*.md`, DAYS, two test pins, pyz), v1.0.358, ADR-0612, README, USER-GUIDE, DESIGN-SYSTEM, CLAUDE.md, HANDOFF and the logs, wheel and nine installers. Correct `PLAN.md`: the column guide is on the page only while no list is loaded (and in the template), not "in Marco's menus".
9. Two independent reviewers, pictures, a test install, **the operator's PASS**, then merge.

## Pull request 3 (clean-up): not begun
Also goes: `--lane-N-ink` in `sf-themes.css` (only the old scripts read them).
