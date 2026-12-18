# Common facts for every agent of session 5 (2026-12-04) — read FIRST

- MAIN TREE: /home/user/Schedule-Manipulation-Analysis-Tool-Experiment, branch claude/nice-fermi-vwsjau at e2a21b07 = main @ bb33bd23 (LODESTAR 2.4.0, the dates at
  the bar, v1.0.307) + stage A (the schedule core). Draft pull request #738. SCRATCHPAD: /tmp/claude-0/s/681654402863/scratchpad.
- You are READ-ONLY in the main tree unless your brief names files you OWN. Never run a git command that
  writes (add / commit / push / stash / checkout / reset / restore / worktree). Never run the whole test
  suite: named files only, ONE pytest process at a time (`python -u -m pytest <files> -q -p no:cacheprovider`).
  Other agents and a test battery share this machine (4 CPUs). Probes and scratch copies live under your
  own scratchpad folder, never in the tree. Python 3.10 (no pytest in it):
  /root/.local/share/uv/python/cpython-3.10-linux-x86_64-gnu/bin/python3.10
- THE UNIT: LODESTAR 2.5.0, native .mpp. BUILT: stage A (reports/schedule_read.py, reports/schedule_slack.py,
  lodestar/mpp_bridge.py) and the dates (2.4.0, on main). NOT BUILT: stage B (D3, D4, the actions, the
  server's sniff and caps, the tables' columns), C (the studio, D5), D2 (D6's painting), E (attack), F (close-out).
- THE CONTRACT: docs/STATE/lodestar-2.4-build/CONTRACT.md. The operator's ask and rulings 1-11 are VERBATIM and
  are the authority. G23-G37 "v2" are the lead's stage-B rulings of 2026-12-02, written against an OLDER tree
  (before the dates work and three merges of main) and BEFORE the operator's rulings 6-11. Where they differ,
  the rulings win:
  * ruling 6 -> G23's comparator: LODESTAR shows the engine's value to two decimals, never truncated. The
    product's Path page now shows two decimals too (#743, ADR-0554): G23's "product discrepancy" text is stale.
  * ruling 7 -> G28: a Summary the file also marks Milestone IS a milestone (confirmed).
  * rulings 8 + 11 -> G34 / G24: every export (PowerPoint, PDF, Excel, the record) carries the slack values,
    the target and both switches whether or not "show driving slack" is on. SLACK DATA ONLY: for everything
    else G7 (only the selected fields leave) and G35 (left-out tasks by count and Unique ID) stand.
  * ruling 9 -> nothing reserves "format 3": readers take formats 1, 2 and 4 and refuse every other number,
    3 included, by today's sentence.
  * ruling 10 -> the dates shipped as LODESTAR 2.4.0 (#744); this unit is LODESTAR 2.5.0.
- docs/STATE/lodestar-2.4-build/STAGE-RULES.md binds every build stage. CLAUDE.md's laws and QC-1/2/3 bind you:
  a claim needs executable evidence (red before green; an oracle independent of what it judges); what you
  could not check is marked UNVERIFIED, never passed in silence. Every document is testimony; the tree is truth.
- The lead's context is nearly full. RETURN COMPACTLY (what your brief asks, nothing more); the detail goes
  into your files on disk, which the next agent reads.
