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

Then, in order: (A) stage C is built but for ruling 16 (groups 1 to 5 are in; head `ab48e3ec` or later). I hold a
test build of that commit and six questions (NEXT-SESSION.md lists them): if I have answered, act on the answers; if
not, ask me again, shortly. (B) Stage D2 (the slide's painters) is PLANNED, not built: `wip/notes/session8/plan9/`. Read
`REVISION-D2.md`, then `D2-PLAN.md` and the six briefs whole; re-run their load-bearing lines on today's tree; rule on
L2 to L6 (L6 is the lead's own: end a bar's finished part at the file's Stop date?); then, with my answers to O1 to O3,
build D2a alone on Opus (builder, verifier, fixer), carry it in as S8-lead.md shows for every group, then the next
groups. Its NUMBERS and LAW 1 items are re-checked by you on Fable before anything merges. (C) After the reset on
2026-12-10: ruling 16, ZF-09, the slack numbers on the real pair, stage E, stage F. Commit with the four
`GIT_AUTHOR_*` / `GIT_COMMITTER_*` variables unset (S8-lead.md says why).
Run the LODESTAR regression set before every push.

How to talk to me: begin every message with "YOU DO:" and the one thing I must do — usually "Nothing." Times in ET.
Plain, short words. When I must run something in PowerShell: one command at a time, with no explanation beside it.
