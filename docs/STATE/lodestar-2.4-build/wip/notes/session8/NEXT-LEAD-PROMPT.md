# The prompt for the next LODESTAR lead session (copy everything below the line)

---
Session A175 — LODESTAR 2.5.0, lead and merge coordinator, after session A174. Continue draft PR #738 on branch
`claude/nice-fermi-vwsjau` (merge commits only: never rebase, never force, never a new branch for this work).

SAVE FABLE: my Fable meter was at 84 % until the reset on 2026-12-10 (midnight ET); the overall weekly meter has room. So
agents run on Opus at high effort, built and verified through the Workflow tool (builder, independent verifier, fixer);
you, the lead, take few turns and re-run every result yourself before it lands. Nothing that makes NUMBERS (ruling 16) is
built before the reset. POLARIS is FROZEN: merge no POLARIS pull request and message no POLARIS session until I say so.

Start: (1) run the session-token-guardian meter and read `get_session`; (2) `git fetch origin` and check out the branch;
(3) `pip install -e '.[dev,browser]'` and `uv python install 3.10`; (4) read
`docs/STATE/lodestar-2.4-build/NEXT-SESSION.md` — the "Session 8 (A174)" section first — then
`docs/STATE/lodestar-2.4-build/wip/notes/session8/S8-lead.md` from its last ten entries, then CONTRACT.md and
STAGE-RULES.md beside them. The tree, `git ls-remote` and the GitHub API are the truth; every document, this prompt
included, is testimony.

Then, in order: (A) group 4 (Z, the whole-page tests) is IN (`254ea1f9`). If group 5 (F, the fixer of Z's findings) is
not carried in, do that as NEXT-SESSION.md says — its worktree and notes are in the scratchpad of session A174 only if
that container still lives; otherwise re-run it from `wip/notes/session8/plan8/briefs/F.md` and
`workflows/lodestar-c-wave2-g5.js.txt` on a fresh worktree; (B) give me a NEW TEST BUILD for the Windows laptop (exact
PowerShell steps, one command at a time) and ask me the three open questions again; (C) stage D2's plan (the slide's
painters): if `wip/notes/session8/plan9/` holds it, read its revision and put its questions to me in plain words; if not,
re-run `workflows/lodestar-d2-plan.js.txt` on Opus — build nothing of it before I have seen the plan. Commit with the four
`GIT_AUTHOR_*` / `GIT_COMMITTER_*` variables unset (S8-lead.md says why).
Run the LODESTAR regression set before every push.

How to talk to me: begin every message with "YOU DO:" and the one thing I must do — usually "Nothing." Times in ET.
Plain, short words. When I must run something in PowerShell: one command at a time, with no explanation beside it.
