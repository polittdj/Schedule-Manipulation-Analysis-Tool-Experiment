# ADR-0564 — The build process is routed, capped and measured: a model per agent, one verify-fix-reverify loop with a stop for the lead, a 1M window, no idle compaction, and gates that match what CI runs

**Status:** Accepted · **Date:** 2026-12-08 · **Amends:** ADR-0240 (the operator's model and audit protocol: which model
does which job), ADR-0393 (QC-2 gains one scoping sentence; every pinned clause stays) · **Authorised by:** the operator,
2026-12-08 ~15:30Z, in session A178, answering the eleven items of the rules audit "1Y 2Y 3Y 4Y 5Y 6Y 7Y 8Y 9Y 10Y 11Y"
· **Evidence:** `docs/STATE/lodestar-2.4-build/wip/notes/session12/RULES-AUDIT-2026-12-08.md` (on PR #738's branch:
the measurements, the eleven items, the critic's attack and the same-day correction to item 2).

## Context — what was measured

The operator asked whether the rules, checks, stops and the token guardian pay for themselves. They also asked which
model to pick for each session (always picking the strongest one was using up the weekly limits). The lead measured this
session's 70 helper agents and its own transcript, de-duplicated by message id:

- **Helpers are the bill.** Helpers were about 96 % of list-price $. By role: verify about 38 %, fix 25 %, plan attack 18 %,
  build 18 %. Fable agents were 43 of 70, about 75 % of $ and 60 % of tokens.
- **Most defects come from first rounds.** In sessions 10 to 12, every wrong-output defect came from a first-round verify
  or from an independent second verifier's first pass. Re-verify rounds found test gaps.
- **One correction the same day.** Pj-v2-r1, a re-verify, found a PRODUCT defect. A fix had put it in (an unscoped
  full-screen rule) and RECORDED it instead of asking. The second verifier had flagged it "for the lead" inside the
  running workflow, where nothing stops for that (ruling R-55, LESSONS 2026-12-08 (b)).
- **Cache expiry.** 37 full prompt-cache re-writes inside agents followed a blocking call of more than 5 minutes. That
  was about 14 % of agent $.
- **Idle compaction fired twice.** It fired at about 450k tokens after about an hour idle. It threw away the lead's
  working context and saved about 0.6 % of $. The token guardian then read that event as a measured wall (451,722) and
  called a false TRIP. The real autocompact threshold was 901,600.
- **`/autocompact 1m` does not last.** It is written only to the container's user settings, so every new cloud session
  started at the 400k default.
- **The rule documents disagree.** 15 rules conflict with each other or are stale, plus one coverage note. Examples:
  who merges, the gate's cost against the stop hook, stale CI check counts, a false-green `node --check` line.

## Decision

1. **A model per agent, set in each workflow script** (amends ADR-0240):
   - The lead runs on Opus 5.5, except a session whose own work is parity, engine, testimony or CUI (stage E's check of
     every NUMBERS / LAW 1 line included): the strongest available model leads that one.
   - Builders and plan attackers run on Opus, effort high. The first verifier runs on the strongest available model (see
     the Gate and its Result below: its move to Opus fell).
   - The second verifier runs on Fable, effort high, on a stage that touches numbers or LAW 1; on any other stage it runs
     on Opus, effort high. While Fable's weekly limit is spent, Opus takes its place, as ruling R-54 already does.
   - A fix that touches only text or tests runs on Sonnet 5.5, under an anti-weakening check: no existing assert is
     deleted or changed without a lead note, and the verifier's red mutants must still go red.
   - A re-verify runs on Opus when the fix touches `src/` or a LAW guard, otherwise on Sonnet.
   - Chores (inventories, log reading, docs) run on Sonnet.
   - **Gate:** before the first verifier moves to Opus for good, an A/B replay runs. Opus, effort high, gets Pj-v1's
     brief against the pre-fix Pj tree. If it does not find both PRODUCT defects that Pj-v1 found, this sub-rule falls
     and the first verifier stays on the strongest model.
   - **Result, 2026-12-08 ~16:30Z:** the replay ran blind (a sandbox holding only what Pj-v1 could read). Opus found 0
     of the 2 PRODUCT defects as defects: it missed the A4 sheet that spills at the 120-character name cap, and it
     measured the full-screen overflow but passed it to the lead as a ruling. **The sub-rule fell:** the first verifier
     runs on the strongest available model. It did find a LAW 1 print gap that predates the build (a POLARIS page
     that prints to several sheets, other than the One-Pager's slide sheets, marks only its first and last sheet), and
     three test gaps. n = 1.
   - Anything parity-, engine-, testimony- or CUI-relevant still stays on the strongest available model (ADR-0240's
     last clause stands).
2. **One verify loop per verifier: verify, fix, re-verify.**
   - The re-verify covers the fix's diff AND re-runs the stage's LAW 1, LAW 2 and numbers guards against the verifier's
     mutants. A survivor of those guards reopens the stage like a PRODUCT finding.
   - Other TEETH and TEXT findings go to a costed backlog, fixed once per stage in stage E. A survivor is dismissed only
     when it is shown to be equivalent, or unreachable on real inputs.
   - **Added after the G5 evidence:**
     - A fixer that changes behaviour beyond its defect may not RECORD it. It returns STOP, names the change, and the
       lead rules.
     - Every workflow return carries a `lead_ruling_needed` field. The script stops that chain when the field is not
       empty, and nothing runs on until the lead has answered.
3. **A next-session card.** Three to five lines (model, effort, Ultracode on or off, and why) at the TOP of the kickoff
   prompt the operator copies, and as the last lines of each session's final message.
4. **A 1M window by default.** `.claude/settings.json` commits `modelSettings` with `autoCompactWindow: 1000000` for
   `claude-opus-5-5` and `claude-sonnet-5-5` (Fable already defaults to 1M). A SessionStart `compact` matcher re-runs
   `.claude/hooks/session_start.sh`, so HANDOFF is injected again after a compaction.
5. **Idle compaction off** for this repo: `"idleCompaction": false` in `.claude/settings.json`.
6. **The token guardian stops running every turn in cloud sessions.** The operator edits their own preference line. The
   lead reads `get_session` at the start and after long waits, and measures used tokens against the smaller of
   `max_tokens` and the autocompact threshold.
7. **Gates that match what CI runs:**
   - Each commit: the statics plus the touched tests.
   - Once per stage join: the whole suite, in CI or in background chunks with the results on disk.
   - Nothing is called green until CI is.
   - The false-green `node --check` line is fixed by open PR #752 (ADR-0560, finding A0923-TST-001). This ADR does not
     touch those lines again; they land when #752 is merged.
8. **Logs:**
   - One ADR per merged PR from now on.
   - SESSION-LOG, HANDOFF-ARCHIVE and LESSONS-LEARNED Part VIII are archived by month, and the file names stay. That
     move is done in one commit by the lead once the open pull requests that edit those files (#748, #750 to #753) are
     merged or closed: moving them under five open PRs would conflict with every one.
   - QC-2 gains one sentence (below). The daily LESSONS rule is unchanged.
9. **Rule-text cleanup**, in this pull request:
   - The conflicts are fixed, and each matching A0923 strict xfail is removed in the same commit. Numbered as in the
     audit's evidence:
     - 2: qc-checker's ruff scope (TST-002).
     - 3: the stale CI check counts (TST-004).
     - 4: full-gate's stale browser-job model (TST-005).
     - 5: who merges.
     - 6: "the full gate before every commit" (decision 7).
     - 7: the timing of state-doc writes against the stop hook.
     - 8: which kickoff document wins.
     - 10: the branch policy of a long-running build PR.
     - 12: the qc-checker against a frozen tree.
     - 13: the model budget (decision 1).
     - 14: tests/README against ADR-0152.
   - Placed elsewhere:
     - Conflict 1 is #752's.
     - Conflicts 9 and 10's half on PR #738's own kickoff prompt are fixed on #738's branch.
     - Conflict 11 (the context-wall instruments) is decision 6 plus the operator's own preference line; the guardian
       skill is the operator's, not the repo's.
     - Conflict 15 (the gate command list restated in seven places) gets a guard that holds every copy equal to
       CLAUDE.md's. It is written after #752 lands, because #752 rewrites those very lines.
   - A guard fails if any `*.orig` or `*.rej` file is tracked.
   - **Who merges:** the LODESTAR lead session squash-merges pull requests, in dependency order, once each one's gates
     hold. This is the operator's ask of 2026-12-04, confirmed by "9Y" on 2026-12-08. A session that is not the lead
     still never merges.
10. **After LODESTAR 2.5 ships**, a new ADR moves the nine installers (and decides the same for `LODESTAR.pyz`) to
    release assets on a version tag, instead of committing about 29 MB with every `src/` commit. A guard will hold
    main's version equal to the newest asset's. Nothing changes before then.
11. **No agent blocks for more than about 4.5 minutes in one tool call.** Long suites run in the background and are
    checked within 4 minutes, so the 5-minute prompt cache stays warm.

### The QC-2 sentence (added, nothing removed)

> Logs over 256 KB (SESSION-LOG, HANDOFF-ARCHIVE, LESSONS-LEARNED, a CI log): search them for what bears on the task;
> reading one whole is not required. Every other artifact is still read whole.

## Consequences

- New cloud sessions start with a 1M window and no idle compaction once this lands on `main`. Settings committed only to
  PR #738's branch would have reached no session, because sessions start from `main`.
- The workflow scripts written after this ADR carry the per-agent `model`, the one loop and the `lead_ruling_needed`
  stop.
- The operator picks a session's model from the card instead of always picking the strongest one.

## UNVERIFIED

- That a cloud session honours the project file's `modelSettings` and `idleCompaction`: the key names were read in the
  Claude Code binary (2.1.339), and the cloud docs name the project file. A new session's `get_session` settles it.
- That Sonnet 5.5 takes a 1M window. If it does not, the setting is ignored for Sonnet and nothing breaks.
- The savings: they are estimates from one session's transcripts (n = 70 agents).
