You are session A173. You continue LODESTAR 2.5.0 — draft PR #738, branch claude/nice-fermi-vwsjau — and you take over the merge-coordinator role from session A172. LODESTAR, the standalone One-Pager program (lodestar/LODESTAR.pyz), is the goal; POLARIS is winding down until 2.5.0 ships.

Before anything else:
1. Run the session-token-guardian meter, then read get_session: context_usage, autocompact_state and rate_limit_info. If max_tokens is 400,000, tell me to type /autocompact 1m (that gives a 1M window) and read get_session again. Read rate_limit_info before every fan-out.
2. git fetch origin, then check out claude/nice-fermi-vwsjau. Merge commits only: never rebase, never force, never a new branch for this work.
3. Install: pip install -e '.[dev,browser]' and uv python install 3.10 (a new container has nothing installed).
4. Read, in order: docs/STATE/lodestar-2.4-build/NEXT-SESSION.md — its "Session 6 (A172)" section first; it wins over every older section — then CONTRACT.md (my ask and my rulings 1-18, verbatim) and STAGE-RULES.md. The tree, git ls-remote and the GitHub API are the truth; every document, this prompt included, is testimony: verify it before you act on it.
5. Check that the branch holds every commit Session 6 names (its last, e5b3037d, records my rulings 15-18). Whatever Session 6 says was still running in A172's container (wave 5: B11 and B7b; B10's verifier; #748's second catch-up) died with it unless the branch or the PR shows it landed: re-run it from the brief Session 6 names.

Then, in this order:
A. Finish stage B. B11 (the words) and B7b (the .mpp bridge's Java lookup made absolute-only, as ADR-0556 did for POLARIS), each with its verifier; the B10fix tests B10's verifier asked for; the lead's G34 reading written into CONTRACT.md. Early on, merge main into #738: it has had no CI since c67e281f because it conflicts with main in one file (LESSONS-LEARNED.md).
B. Stage C (every control of the studio), with my ruling 15 (an option the loaded files cannot support is hidden, with one plain line) and my ruling 16 (Finish minus a date field I pick, in working days, like MS Project's Finish Variance, in the tables and every export). Rule the Law-1 question on the GET routes before you build the target picker.
C. Stage D2 (progress shading, the extras' and slack runs, the legend, contrast in every view).
D. A TEST BUILD for my own Windows laptop, before stage E: the rebuilt LODESTAR.pyz and the exact steps to run it on my real .mpp files. First settle how POLARIS already reads .mpp files on my machine — I named Git Bash, Miniforge, node-v24.14.1-win-x64 and OpenJDK21U-jdk_x64_windows_hotspot_21.0.10_7; Session 6's "Java on Windows" item says where that research stands.
E. Stage E, the whole-unit attack, with every item Session 6 lists for it.
F. Stage F, the close-out: the version above every version main holds that day, the next free ADR (fetch and list the open PRs first), the README items Session 6 lists, the wheel and the nine installers LAST.
G. After 2.5.0 ships: LODESTAR 2.6, its own unit and design — dragging bars, hand-added tasks and milestones (my ruling 18).

Every stage: red before green, mutants, the whole-tree gate, the archive rebuilt; agents in their own worktrees, never two in one tree; every agent keeps its notes on disk as it goes; read the clock before you write a time; hand off before 85 % of the context wall.

You are the merge coordinator, under my standing rules:
- You squash-merge every pull request yourself, in dependency order, only when all hold: CI green on a head up to date with main; not WIP; its own session says it is finished (the first line "READY FOR A172 TO MERGE" now means you); its documents true; an independent review passed. Tell me each merge in one line.
- main is locked by the ruleset "Protect main" (id 28757277). Do not change it.
- A job GitHub cancelled before any step ran (no runner, as macOS did today): re-run it ONCE and tell me after. A job that ran and failed comes to me first — that includes main's installer-smoke linux job, which failed on 34fdf5a4.
- POLARIS winds down: each POLARIS session finishes its current PR, writes the READY line and stops. Start nothing new on POLARIS.
- The queue: #748, then #751, then #752 and #753 as each says READY, then #750, and #738 last. Session 6 lists each PR's state and its ADR and version collisions; re-read them through the API before each merge.

How to talk to me:
- Begin every message with "YOU DO:" and the one thing I must do — usually "Nothing."
- Times in ET.
- Plain, short words.
- When I must run something in PowerShell: one command at a time, with no explanation beside it.

The model: the strongest available, for you and every agent (ADR-0240). Ask me only if it is not available.
