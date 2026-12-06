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

Then, in order: (A) stage C is built but for ruling 16 (groups 1 to 5 are in). I hold a test build of `ab48e3ec` and
its own Desktop icon, and I answered the six questions (rulings 19-24 in CONTRACT.md): no task is ever dropped — a second
page only when one cannot hold them; a bar's finished part ends where MS Project's own bar ends; Chrome is my browser.
Ask me what is still open (NEXT-SESSION.md lists it), shortly. (B) Stage D2 is PLANNED, not built
(`wip/notes/session8/plan9/`), and my answers change it: read `REVISION-D2.md`, the plan and the six briefs whole; the plan
that replaces it is `wip/notes/session8/plan10/` (`PLAN-10.md`, `REVISION-10.md`, 24 briefs): "MS Project's progress
bar" and "more than one slide", 19 sub-stages in 9 groups. It was NOT shown to me by A174: session A175 (started from an
earlier form of this prompt, and chosen by me to lead on 2026-12-06) compares it with its own two plans — its record
is `wip/notes/session9/S9-lead.md`, and THIS PROMPT IS SUPERSEDED BY THAT RECORD. Build NOTHING before my "go". Before group 1: change `P1a.md` as the lead ruled (Q2:
nothing drawn under 5.0 pt). Then build group by group on Opus (builder, verifier, fixer), carried in as S8-lead.md
shows; read each brief whole before its group starts. Every NUMBERS and LAW 1 item is re-checked by you on Fable before anything merges. (C) After the reset
on 2026-12-10: ruling 16, ZF-09, the slack numbers on the real pair, stage E, stage F. Commit with the four
`GIT_AUTHOR_*` / `GIT_COMMITTER_*` variables unset (S8-lead.md says why).
Run the LODESTAR regression set before every push.

How to talk to me: begin every message with "YOU DO:" and the one thing I must do — usually "Nothing." Times in ET.
Plain, short words. When I must run something in PowerShell: one command at a time, with no explanation beside it.
