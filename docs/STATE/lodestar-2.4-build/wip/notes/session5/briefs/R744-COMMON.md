# The record of #744 — common facts (read FIRST)

- #744 (LODESTAR 2.4.0, ADR-0555, v1.0.307) was squash-merged by the operator while its close-out documents were
  an UNFINISHED snapshot. main (bb33bd23) therefore carries documents written BEFORE their audits: three markers
  stand where a gate result belongs (@@GATE@@, @@LOG-GATE@@, @@ADR-GATE@@), some sentences call the audits and the
  gate finished, and they count two snapshots where there were three. main's docs/STATE/HANDOFF.md is injected
  into every session at start, so it must be TRUE.
- THE JOB: a documents-only correction on branch claude/modest-bell-r39bw3 (= main @ bb33bd23), in the worktree
  /tmp/claude-0/s/681654402863/scratchpad/wt-744. ONLY these files may change: docs/STATE/HANDOFF.md, docs/STATE/SESSION-LOG.md,
  docs/STATE/LESSONS-LEARNED.md, docs/STATE/NEXT-SESSION-PROMPT.md, docs/adr/0555-*.md, docs/USER-GUIDE.md,
  docs/DESIGN-SYSTEM.md, lodestar/README.md. No file under src/, tests/, tools/, installer/; NO new ADR number, NO
  version bump, NO rebuild of the archive, wheel or installers. If a correction would force a rebuild (a lockstep
  or pin test over one of those documents goes red), STOP that correction and report it instead.
- THE EVIDENCE is in /home/user/Schedule-Manipulation-Analysis-Tool-Experiment/docs/STATE/lodestar-2.4-build/wip/notes/closeout-744 (on another branch's checkout — read it there, never copy it into the worktree):
  README.md (the map: read it first), audit-numbers-findings.json and verdicts-numbers.json (16 findings: 10
  confirmed, 3 partial, 3 REFUTED — N07, N08, N09 are NOT to be applied), audit-prose-findings.json (18 findings
  whose re-derivation was NOT finished: verify-prose-NOTES.md is partial), verify-numbers-NOTES.md,
  compat-probe-2.2.2-vs-2.4.0.json, and fix-and-gate-workflow.js.txt whose LEAD FACTS L1-L9 are the events the
  documents must be brought up to. All of it is TESTIMONY: re-derive before you apply.
- FACTS TO READ YOURSELF from the API (gh api repos/polittdj/schedule-manipulation-analysis-tool-experiment/...;
  REST only): #744's merge (pulls/744: merged_at, merge_commit_sha, head.sha), the tree comparison of the squash
  with the green head (git/commits/<sha> -> tree.sha), the check runs on the head, and main's own runs for
  bb33bd23 (actions/runs?head_sha=...; CI #2096 was still in progress at 04:20Z on 2026-12-04, installer-smoke
  #876 success). A fact you could not read is written as NOT READ, never guessed. Read the clock (date -u) in
  the command that writes a time.
- RULES: CLAUDE.md's laws and QC-1/2/3. Never run a git command that writes; the lead commits. Every python /
  pytest command in the worktree runs with PYTHONPATH=/tmp/claude-0/s/681654402863/scratchpad/wt-744/src. ONE pytest process at a time, niced
  (`nice -n 10`): other agents share this 4-CPU machine and have priority. Write no sentence that promises a
  later commit or a "follow-up": the operator merges the moment CI is green, so every document must be true as
  it stands. Commit messages, documents and the pull request carry NO model name.
- The lead's context is nearly full: RETURN COMPACTLY; the detail goes into your files under /tmp/claude-0/s/681654402863/scratchpad/r744/.
