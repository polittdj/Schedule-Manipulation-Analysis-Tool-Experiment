# Paste this into a new Claude Code session on this repository (WORKING FILE: deleted at close-out)

```
Continue the LODESTAR 2.4 build — draft PR #738, branch claude/nice-fermi-vwsjau (do NOT start a new branch;
push to that branch, merge commits only, never rebase or force).

Before anything else: run the session-token-guardian meter; `git fetch origin`; check out
claude/nice-fermi-vwsjau; list the open pull requests; in a new container run
`pip install -e '.[dev,browser]'` (nothing is installed) and `uv python install 3.10`. Read, in order:
  1. docs/STATE/lodestar-2.4-build/NEXT-SESSION.md  (its NEWEST "Session N" section wins over older ones)
  2. docs/STATE/lodestar-2.4-build/CONTRACT.md      (my ask verbatim, my rulings 1-11 verbatim, flags G1-G37)
  3. docs/STATE/lodestar-2.4-build/STAGE-RULES.md   (how every stage works; the environment-only reds)
The tree and the API are the truth; every document is testimony — verify before acting on it.

Session 3 ended with my rulings 6-11 (CONTRACT.md): the 2.3 unit is shelved, and #738 is SPLIT — the dates at
the bar ship first as their own pull request (LODESTAR 2.4.0, on a new branch from main), then #738 continues as the
native-.mpp unit (LODESTAR 2.5.0). Do the steps of NEXT-SESSION.md's "session 3's FINAL list" in order; read each red
CI job's OWN log line; the installers' embedded-wheel lockstep is expected red on #738 until its close-out; spend no
re-run without me. Ask me which model to use if the strongest one is available again (ADR-0240); I last said "continue using
Opus 5.5".
```
