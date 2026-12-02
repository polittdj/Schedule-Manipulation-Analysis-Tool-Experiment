# Paste this into a new Claude Code session on this repository (WORKING FILE: deleted at close-out)

```
Continue the LODESTAR 2.4 build — draft PR #738, branch claude/nice-fermi-vwsjau (do NOT start a new branch;
push to that branch, merge commits only, never rebase or force).

Before anything else: run the session-token-guardian meter; `git fetch origin`; check out
claude/nice-fermi-vwsjau; list the open pull requests; in a new container run
`pip install -e '.[dev,browser]'` (nothing is installed) and `uv python install 3.10`. Read, in order:
  1. docs/STATE/lodestar-2.4-build/NEXT-SESSION.md  (its NEWEST "Session N" section wins over older ones)
  2. docs/STATE/lodestar-2.4-build/CONTRACT.md      (my ask verbatim, my five rulings verbatim, flags G1-G22)
  3. docs/STATE/lodestar-2.4-build/STAGE-RULES.md   (how every stage works; the environment-only reds)
The tree and the API are the truth; every document is testimony — verify before acting on it.

The dates-at-the-bar work is IN the tree since session 3 (3262dfc). Read the CI run of the branch's last
push (each red job's OWN log line; the installers' embedded-wheel lockstep is expected red until close-out;
spend no re-run without me), then proceed in the order the newest section gives: stages B, C, D2, E, F.
Ask me which model to use if the strongest one is available again (ADR-0240); I last said "continue using
Opus 5.5".
```
