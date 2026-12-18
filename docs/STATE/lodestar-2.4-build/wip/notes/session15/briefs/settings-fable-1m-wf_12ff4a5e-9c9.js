export const meta = {
  name: 'settings-fable-1m',
  description: "The operator's answer 5: add Fable 5.2's 1M auto-compact window to the repo's settings in its own pull request from main, with the ADR that corrects ADR-0564's fallen premise; then an independent review",
  phases: [
    { title: 'Build', detail: 'settings line, ADR-0567, state documents (session-close ritual)', model: 'sonnet' },
    { title: 'Review', detail: 'independent review of the diff, by running', model: 'opus' },
  ],
}
const M = '/home/user/Schedule-Manipulation-Analysis-Tool-Experiment'
const S = '/tmp/claude-0/s/563901153162/scratchpad'
const FACTS =
  `FACTS (measured by the lead of session A181 on 2026-12-10; quote them, do not embellish them): ` +
  `(1) ADR-0564 decision 4 reads: ".claude/settings.json commits modelSettings with autoCompactWindow: 1000000 for claude-opus-5-5 and claude-sonnet-5-5 (Fable already defaults to 1M)". ` +
  `(2) This session, a Fable 5.2 cloud session created 2026-12-10 13:00Z from main @ 54c5c962, began with \`get_session\` reporting context_usage.max_tokens 400,000 and autocompact_state {effective_window 380,000, threshold 367,000, source "experiment", enforced true}. It reached 72 % of that wall (264,623 of 368,000) within about 90 minutes, before any build work. ` +
  `(3) After the operator typed \`/autocompact 1m\`, \`get_session\` reported max_tokens 1,000,000, threshold 901,600, effective_window 980,000, source "settings"; the command had written {"modelSettings": {"claude-fable-5-2": {"autoCompactWindow": 1000000}}} into the CONTAINER's own ~/.claude/settings.json, which does not outlive the session (ADR-0564's own second observation). ` +
  `(4) The operator then typed \`/autocompact keep all\` ("Kept 1M · models on auto set to 1M") and said, verbatim: "keep autocompact for all models at 1M". Asked "Add Fable 5.2 to the repo's settings so new sessions start at 1M? ... I can't promise it works — I haven't verified a repo setting beats whatever set the 400k", they answered "5 yes". ` +
  `(5) UNVERIFIED and to be written as such: whether a project-file modelSettings entry for claude-fable-5-2 beats the "experiment" source in a NEW cloud session; the next Fable session's first \`get_session\` settles it (if it still reads 400,000, the entry did not win, and the operator types \`/autocompact 1m\` as before). `
const RET = {
  type: 'object',
  properties: {
    status: { type: 'string' },
    files_changed: { type: 'array', items: { type: 'string' } },
    adr_number: { type: 'string' },
    gate: { type: 'string' },
    findings: { type: 'array', items: { type: 'string' } },
    unverified: { type: 'array', items: { type: 'string' } },
    lead_ruling_needed: { type: 'string' },
  },
  required: ['status', 'files_changed', 'gate', 'findings', 'unverified', 'lead_ruling_needed'],
}
phase('Build')
const b = await agent(
  `You are making ONE small process change in the repository \`${M}\` (the MAIN checkout, on branch \`claude/quirky-bell-uuce65\`, which is at origin/main 54c5c962; run \`git -C ${M} status -sb\` first: it must be clean and on that branch, else STOP). You do NOT run git add / commit / push: the lead commits. You touch NOTHING under \`src/\`, \`tests/\`, \`lodestar/\`, \`tools/\`, \`00_REFERENCE_INTAKE/\`. No version bump, no wheel, no installer (no shipped code changes). ` +
  FACTS +
  `DO: (a) In \`.claude/settings.json\` add to \`modelSettings\` the entry \`"claude-fable-5-2": {"autoCompactWindow": 1000000}\` beside the two that are there (keep the file's formatting; it must still parse as JSON; change nothing else). ` +
  `(b) Write the ADR: first run \`git -C ${M} fetch origin\` and check that no open pull request already holds the number you take (\`gh api "repos/polittdj/Schedule-Manipulation-Analysis-Tool-Experiment/pulls?state=open&per_page=50" --jq '.[].number'\` then for each \`gh api repos/polittdj/Schedule-Manipulation-Analysis-Tool-Experiment/pulls/<n>/files --jq '.[].filename' | grep docs/adr/\`); the highest on main is 0566, so 0567 unless taken. File \`docs/adr/0567-<slug>.md\`, in the house form of \`docs/adr/0564-*.md\` (read that ADR WHOLE first, and 0566 for the current form): title; status; context (the facts above, with the times); decision (the one settings entry; ADR-0564 decision 4's parenthesis "(Fable already defaults to 1M)" is CORRECTED: it fell on 2026-12-10 — say what was observed instead; do NOT edit ADR-0564's own file except, if the house style does it, a one-line "amended by ADR-0567" pointer at its top: look at how earlier ADRs mark an amendment and follow it, or leave 0564 alone); consequences; UNVERIFIED (fact 5, in plain words). Plain language, no hype, no claim beyond the facts. ` +
  `(c) The state documents, by the repo's ritual — invoke the \`session-close\` skill (Skill tool) and follow it for a docs-only change: \`docs/STATE/HANDOFF.md\` is ROTATED (its current section moves to the TOP of \`docs/STATE/HANDOFF-ARCHIVE.md\` demoted to "# (prior) Handoff …", and a new short section replaces it: what this change is, ADR-0567, that the LODESTAR build #738 is in stage E under lead A181 and is NOT touched by this pull request, the next-session card kept as the current HANDOFF states it unless ADR-0564 says otherwise); \`docs/STATE/SESSION-LOG.md\` gets an appended entry; \`docs/STATE/LESSONS-LEARNED.md\` Part VIII gets a dated entry (the lesson: "a default read once from a binary is a claim about one day — re-read \`get_session\` at the start of every session"; write it in the log's own voice). Keep every sentence TRUE WITHOUT A FOLLOW-UP: no pull request number is known yet — say "found by its branch name claude/quirky-bell-uuce65"; CI results are "not yet run", never promised. If the kickoff prompt file the ritual names (\`docs/STATE/NEXT-SESSION-PROMPT.md\` or similar) must be refreshed by the ritual, do the minimum it requires and say what you changed. ` +
  `(d) Check whether CLAUDE.md or any skill under \`.claude/skills/\` states the old premise ("Fable already defaults to 1M" or the like — grep): if one does, do NOT edit CLAUDE.md (it is pinned by tests/test_standing_rules.py and is the operator's): report it in \`findings\`. ` +
  `(e) THE GATE for this change: \`cd ${M} && python -m pytest tests/test_state_docs.py tests/test_standing_rules.py -q -p no:cacheprovider\`, then \`python -m pytest tests/audit/test_audit_20260923_tst.py -q -p no:cacheprovider\` and \`python -m pytest tests/guards/test_precommit_blocklist.py -q -p no:cacheprovider\` (each alone, summary line read; run them ONCE BEFORE your edits too, so a red that was already there is named, not chased); \`python -m ruff check .\`; \`python -m ruff format --check .\`; \`python -c "import json;json.load(open('.claude/settings.json'))"\`; and grep the tests for any other reader of the three documents you touched (\`grep -rln "HANDOFF\\|SESSION-LOG\\|LESSONS-LEARNED\\|docs/adr" tests | head -30\`) and run each such file alone. No test may be edited. ` +
  `Return the structured fields: status, files_changed, adr_number, gate (the summary lines), findings, unverified, lead_ruling_needed (anything the lead must rule; empty otherwise).`,
  { label: 'build:settings-pr', phase: 'Build', model: 'sonnet', effort: 'high', schema: RET })
if (!b) return { failed: 'builder returned nothing' }
if (b.lead_ruling_needed) return { stopped: 'builder needs the lead', build: b }
phase('Review')
const r = await agent(
  `You are the INDEPENDENT REVIEWER of a small uncommitted process change in \`${M}\` (branch claude/quirky-bell-uuce65; see it with \`git -C ${M} status --short\` and \`git -C ${M} diff\`, plus the untracked ADR file). You edit nothing and run no git that changes anything. Another agent made it; assume it is wrong until your own check agrees. ` + FACTS +
  `CHECK, by running and by reading the whole diff: (1) \`.claude/settings.json\`: exactly one entry added, valid JSON, nothing else moved (diff it). (2) The ADR: every sentence against the FACTS above and against \`docs/adr/0564-*.md\` (read it whole): is anything claimed that the facts do not carry (for example that the setting WORKS — it is UNVERIFIED)? Is the fallen premise quoted exactly? Is the number free on main and on every open pull request? ` +
  `(3) The state documents: HANDOFF.md has exactly ONE "# (prior)" heading and is under 64 KB; the old section sits verbatim at the top of HANDOFF-ARCHIVE.md (diff the moved text against \`git -C ${M} show HEAD:docs/STATE/HANDOFF.md\`); SESSION-LOG and LESSONS-LEARNED only APPENDED to (no earlier line changed: \`git diff\` shows additions only); every sentence true without a follow-up commit (no promised number, no "CI green"). Does the new HANDOFF tell the next session the truth about the LODESTAR build (#738 in stage E, untouched here)? ` +
  `(4) Nothing under src/, tests/, lodestar/, tools/, 00_REFERENCE_INTAKE/ changed. (5) Re-run the gate yourself: \`python -m pytest tests/test_state_docs.py tests/test_standing_rules.py -q -p no:cacheprovider\`; every test file that reads the touched documents, one at a time; \`python -m ruff check .\`; \`python -m ruff format --check .\`. (6) TEETH on the one new claim: in a scratch copy of the docs (\`cp -r ${M}/docs ${S}/build/scratch/settings-review/\` is enough for a reading check), remove "0567" from HANDOFF.md and confirm \`tests/test_state_docs.py\` would go red (run it against a scratch copy of the tree made with \`git -C ${M} worktree\`-free means: \`cp -r\` the files the test reads, or read the test and say exactly which assertion fires). ` +
  `Return the structured fields: status ("PASS" or "CHANGES NEEDED"), findings (each: what is wrong, where, the fix), gate, unverified, lead_ruling_needed.`,
  { label: 'review:settings-pr', phase: 'Review', model: 'opus', effort: 'high', schema: RET })
return { build: b, review: r || { failed: 'reviewer returned nothing' } }
