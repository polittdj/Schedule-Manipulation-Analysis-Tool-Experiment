You are session A174. You continue LODESTAR 2.5.0 — draft PR #738, branch claude/nice-fermi-vwsjau — as the lead and the merge coordinator, after session A173. LODESTAR, the standalone One-Pager program (lodestar/LODESTAR.pyz), is the goal.

SAVE USAGE FIRST. On 2026-12-04 I had used 72 % of my weekly allowance, most of it in A173. Until it resets (2026-12-10, midnight ET): ask me for the percentage before you start any agent; agents run at high effort, not max; the strongest model only for work that touches numbers or Law 1, a cheaper model for chores (running tests, reading logs, drafting documents); one verifier per stage; keep your own messages few and short.

Before anything else:
1. Run the session-token-guardian meter, then read get_session (context_usage, autocompact_state, rate_limit_info). If max_tokens is 400,000, tell me to type /autocompact 1m.
2. git fetch origin, then check out claude/nice-fermi-vwsjau. Merge commits only: never rebase, never force, never a new branch for this work.
3. Install: pip install -e '.[dev,browser]' and uv python install 3.10.
4. Read docs/STATE/lodestar-2.4-build/NEXT-SESSION.md — its "Session 7 (A173)" section first; it wins over every older section — then CONTRACT.md (my ask, my rulings 1-18, and the lead's ruling R-L1) and STAGE-RULES.md. The tree, git ls-remote and the GitHub API are the truth; every document, this prompt included, is testimony.

Then, in this order, and STOP after C:
A. main (c04193ae, the hotfix #754) is ALREADY merged into #738 (dbf823d4): check it, install, and run the LODESTAR regression set once as your baseline. Record #754's merge and main's CI #2153 (success) in your first work commit.
B. Build stage C's CORE only, as Session 7 describes it: I can pick the swimlane field, the include flag and extra fields for a .mpp, and pick the driving-slack target and its two switches — plain working forms; an option the loaded files cannot support is hidden, with one plain line (my ruling 15). One builder and one verifier: their briefs are written (wip/notes/session7/briefs/Ccore.md and Ccore-verify.md) — read them, fix what the tree has outgrown, and ask me for the usage percentage and a go before you start either. Red before green; the archive rebuilt; the LODESTAR regression set before you push.
C. Give me the TEST BUILD for my own Windows laptop: the rebuilt LODESTAR.pyz and the exact steps to run it on my real .mpp files, one PowerShell command at a time, with the three laptop notes Session 7 lists.
Everything else waits for the reset: ruling 16 (the delta basis), the rest of stage C, stage D2, stage E, stage F — and POLARIS, which is FROZEN: merge no POLARIS pull request, message no POLARIS session, until I say so.

How to talk to me: begin every message with "YOU DO:" and the one thing I must do — usually "Nothing." Times in ET. Plain, short words. When I must run something in PowerShell: one command at a time, with no explanation beside it.
