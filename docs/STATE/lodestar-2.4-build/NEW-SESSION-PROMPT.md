# Paste this into a new Claude Code session on this repository (WORKING FILE: deleted at close-out)

```
Continue the LODESTAR 2.4 build — draft PR #738, branch claude/nice-fermi-vwsjau (do NOT start a new branch).

Before anything else: run the session-token-guardian meter; `git fetch origin`; check out
claude/nice-fermi-vwsjau; list the open pull requests; read, in order:
  1. docs/STATE/lodestar-2.4-build/NEXT-SESSION.md  (where every stage stands, what is next, what is owed)
  2. docs/STATE/lodestar-2.4-build/CONTRACT.md      (my ask verbatim, my five rulings verbatim, flags G1-G20)
  3. docs/STATE/lodestar-2.4-build/STAGE-RULES.md   (how every stage works)
Then do step 0 of NEXT-SESSION.md first: main moved (7b05064a) and the PR conflicts, so no CI has run on
the schedule core yet. Merge origin/main, push, and read each red job's OWN log line; the installers'
embedded-wheel lockstep test is expected red until close-out; spend no re-run without me.

The dates-at-the-bar work is NOT in the tree: it is docs/STATE/lodestar-2.4-build/wip/dates-layout.patch.
Recreate the worktree from main @ 78685917 and `git apply` it if the old scratchpad is gone.

Tell me in three sentences what you found and whether it matches NEXT-SESSION.md, then proceed in the order
it gives: finish stage D1c if its notes say it is unfinished, merge the dates work into the main tree BEFORE
stage B, push for CI, then stages B, C, D2, E, F. Ask me which model to use if the strongest one is available
again (ADR-0240); I last said "continue using Opus 5.5".
```
