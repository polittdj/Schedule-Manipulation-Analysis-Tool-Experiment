Session A177 — LODESTAR 2.5.0, lead and merge coordinator, after session A176. Continue draft PR #738 on branch
claude/nice-fermi-vwsjau (merge commits only: never rebase, never force, never a new branch). A176 built and pushed G1
{D2a, P0, D2t}; its context reached the hand-off line, so G2 was not started.

SAVE FABLE until the reset (2026-12-10 05:00Z): agents on Opus at high effort through the Workflow tool (builder,
independent verifier, fixer — and a SECOND independent verify of anything that makes a number: A176's second verify of D2a
found two real defects the first verifier passed); the lead takes few turns and re-runs every result before it lands.
Nothing that makes NUMBERS (ruling 16) is built before the reset; every NUMBERS / LAW 1 line waits for a Fable check
(stage E). POLARIS PRs stay FROZEN (this LODESTAR PR may touch shared product files: POLARIS²'s One-Pager pagination is
INSIDE 2.5.0).

Start: (1) the session-token-guardian meter (CONTEXT_CEILING=400000) and get_session — say which model the lead runs on;
(2) git fetch origin; check out the branch; (3) pip install -e '.[dev,browser]' and uv python install 3.10; (4) read
docs/STATE/lodestar-2.4-build/wip/notes/session10/S10-lead.md WHOLE, then session10/LEAD-RULINGS-A176.md WHOLE (it
OVERRIDES the briefs: L-1 reversed — no summary is ever shaded; L-15/L-15a — the done part rounded to whole drawn days in
exact microseconds, a part that rounds to 0 draws nothing; L-16 — shade_shows decides in whole days), then
session9/planR/PLAN-R.md (the ONE plan; G2 = {Pa, D2b, D2c}, G3 = {Px, D2p}, G4 = {Pb, Pq}, G5 = {Pj, D2e}, G6 = {Pe}). Set B
to YOUR scratchpad's build/ and copy session9/planR, planP and session10/LEAD-RULINGS-A176.md into it. CONTRACT.md rulings
19-28 are the operator's words. The tree, ls-remote and the API are the truth; every document is testimony.

The operator's answers (A176, 2026-12-06): the key reads "Shaded: work done through the Stop date"; extra slides one at a
time with arrows; POLARIS² daylight's finished part DARKER; "round it to whole days for now" (L-15 — the lead's definition,
UNVERIFIED against MS Project's own drawing).

Then: (A) write the G2 briefs (Pa, D2b, D2c) under the rulings — shade_part now takes FOUR arguments (schedule=bool(shape));
the record's 12th cell is written on complete non-summary rows too ("1.0"); the deck oracle P0 (tests/reports/deck_oracle.py,
deck_population.py, test_onepager_deck.py) holds six tests skipped "deleted by Pa when the deck seam exists" — Pa deletes
those skips; P0's population on the old layouts is 526 green / 122 red (PLAN-R's 531/117 counts the five AT_THE_FLOOR cases
at 4.6 pt as one-page — UNVERIFIED until Pa). (B) Build G2 in three worktrees at the head (builder, verifier, fixer, then a
second independent verify for D2b/D2c), carry in as session10/S10-lead.md shows (every changed source line read; red on the
old source, green on the new; the archive rebuilt ONCE in a carry-in worktree; the regression set there — python -u -m
pytest tests/reports tests/lodestar tests/web/test_monolith_split_contract.py -k "not pdfdetach" -q -p no:cacheprovider with
LODESTAR_PYTHON310 set — A176's last green is in S10-lead.md — plus the twelve POLARIS² non-browser files PLAN-R lists).
Then G3 … G6. (C) After the reset: ruling 16, ZF-09, the slack numbers on the real pair, stage E (every NUMBERS line of
LEAD-RULINGS-A176 included), stage F.

KNOWN, not ours: tests/lodestar/test_lodestar_schedule_page_browser.py::test_mutation_schedule_forms_left_to_navigate_are_counted
hangs "timed out: CURRENT loaded" about 3 runs in 50 on cc165f5 too (an older race in the test helper, cause UNVERIFIED).
KNOWN, a finding: cc165f5's reader refuses a 2.5 export with any complete task ("wider than eleven cells"); the released
2.4.0 binary is UNVERIFIED.

Commit with GIT_AUTHOR_* / GIT_COMMITTER_* unset. Run the regression set before every push, ALWAYS via run_in_background
(a bare "&" after an "&&" chain backgrounds the whole chain and dies with the call). Keep notes between pushes in the
scratchpad so the stop hook has nothing uncommitted to push.

How to talk to the operator: begin every message with "YOU DO:" and the one thing they must do — usually "Nothing." Times
in ET. Plain, short words. PowerShell: one command at a time, no explanation beside it.
