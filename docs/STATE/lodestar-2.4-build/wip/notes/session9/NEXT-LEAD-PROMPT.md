Session A176 — LODESTAR 2.5.0, lead and merge coordinator, after session A175. Continue draft PR #738 on branch
claude/nice-fermi-vwsjau (merge commits only: never rebase, never force, never a new branch). A174 has stood down; A175's
context ran out at 02:38Z 2026-12-06 before anything was built.

SAVE FABLE until the reset (2026-12-10 05:00Z): agents on Opus at high effort through the Workflow tool (builder,
independent verifier, fixer); the lead takes few turns and re-runs every result before it lands. Nothing that makes NUMBERS
(ruling 16) is built before the reset; every NUMBERS / LAW 1 line waits for a Fable check (stage E). POLARIS PRs stay FROZEN
(this LODESTAR PR may touch shared product files: the operator put POLARIS²'s One-Pager pagination INSIDE 2.5.0).

Start: (1) the session-token-guardian meter (CONTEXT_CEILING=400000) and get_session — say which model the lead runs on;
(2) git fetch origin; check out the branch; (3) pip install -e '.[dev,browser]' and uv python install 3.10; (4) read
docs/STATE/lodestar-2.4-build/wip/notes/session9/S9-lead.md WHOLE (short), then session9/planR/PLAN-R.md (the ONE plan, its
rulings table at the end) and planR/briefs/ (_COMMON-R.txt, D2a.md, P0.md, D2t.md). The briefs name B as A175's scratchpad:
set B to YOUR scratchpad's build/ and copy session9/planR, planP, plan9-rev and session8/plan9 into it first. CONTRACT.md
rulings 19-28 are the operator's words. The tree, ls-remote and the API are the truth; every document is testimony.

Then: (A) RULE on PLAN-R's lead decisions L-1 … L-13 and the attack's GAPs (A175's leanings, not rulings: RA-03 says MS
Project draws no progress on a summary, so L-1 "a 100 % summary is shaded whole" looks wrong; RA-04 restore the
"target_name non-empty" check; RA-01 add the witness test). (B) ASK THE OPERATOR, short, in one question box: the legend's
words ("Shaded: work done through the Stop date"?); extra slides one at a time with arrows (recommended) or stacked down the
page; POLARIS² daylight's finished part comes out darker than its bar on 7 of 10 colours (accept, or make it lighter and
lose text contrast); optionally one MS Project screenshot of UID 6997 to settle whether its progress bar rounds to whole
days. (C) Build G1 {D2a, P0, D2t} in three worktrees at the head (builder, verifier, fixer each), carry in as
session8/S8-lead.md shows (every changed source line read; red on the old source, green on the new; the archive rebuilt
once; the LODESTAR regression set: python -u -m pytest tests/reports tests/lodestar tests/web/test_monolith_split_contract.py
-k "not pdfdetach" -q -p no:cacheprovider with LODESTAR_PYTHON310 set — last green: "4227 passed, 1 skipped, 2 deselected"),
then G2 … G6. (D) After the reset: ruling 16, ZF-09, the slack numbers on the real pair, stage E, stage F.

Commit with GIT_AUTHOR_* / GIT_COMMITTER_* unset. Run the regression set before every push, ALWAYS via run_in_background
(a bare "&" after an "&&" chain backgrounds the whole chain and dies with the call). Keep notes between pushes in the
scratchpad so the stop hook has nothing uncommitted to push.

How to talk to the operator: begin every message with "YOU DO:" and the one thing they must do — usually "Nothing." Times
in ET. Plain, short words. PowerShell: one command at a time, no explanation beside it.
