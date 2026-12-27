# DRAFT recommendations v2 (lead's draft — to be ATTACKED before it is reported)

## Measured base
Session A178 window 2026-12-07 18:34Z .. 2026-12-08 11:31Z. Dollar figures are API list-price equivalents
(Opus 5.5 $4/$20/cache-read $0.20; Fable 5.2 $8/$40/$0.20; Sonnet 5.5 $2/$10/$0.10; cache write 1.25x input).
The operator's plan meters (a Fable-only weekly meter and an overall weekly meter) are NOT visible to the session;
$ is a proxy for them, not the meter. get_session: cache_read 1.32B, output 5.63M, cost_usd 758.
- 70 helper agents ~97% of tokens; the lead (main thread) ~2-3% (114 turns, median context 370k).
- Spend by role: verify 37%, fix 26%, plan-attack (draft/ATK/CRITIC) 18%, build 18%.
- Spend by model: 43 Fable agents = 75% of $; 27 Opus agents = 25%.
- This session's 28 verifier runs: PRODUCT defects found = 2, both in ONE first-round verify (Pj-v1). All later rounds
  found TEETH (a hand-made mutant survives / a flaky test) or TEXT (a comment is false).
- Sessions 9-12 (53 verify RETURN files): every product defect was found by a FIRST-round verify (Pj-v1, Pa-v1) or by
  the FIRST pass of the one independent second verifier (D2a-v2-A: ZeroDivisionError + a self-refused restore, missed by
  the lead's line-by-line read, the first verifier and the fixer; Opus at high). No re-verify round (-r1/-r2/-r3) found one.
  History adds: D2p v2..v2-r3 "the product is correct" x4; D2a-fix2 "FIX-NEEDED, for TESTS ONLY".
- Ps: ~102 product lines, 744 test lines, 17 agents, 9 verify rounds (incl. side-stage PsX2), $146, 0 product defects.
- Restart / weekly-limit re-runs: $97 = 13.7% of agent spend (8 agents re-run from zero). Container restarts ~every 2 h.
- Fable's weekly limit stopped running agents on 2026-12-04 (six agents killed) and 2026-12-08 07:20Z.
- Repo clone (SHALLOW, oldest 2026-09-18): .git 1.5 GB; installer/ = 1,167 MB = 75.5% (9 files x 3.2 MB rewritten per
  src commit; 41 commits). The lockstep test (ADR-0148) exists because of a real incident (operator reinstalled and got
  stale JS). CI on the branch: 69 runs: 5 success / 20 failure / 44 cancelled; 5 of 5 sampled failures include the
  installer lockstep test (stale installers) — i.e. red by construction between a src commit and the rebuild.
- Dec 1-8 commits (the shallow window): ~139 non-merge; 72 touch ONLY docs/STATE or docs/adr; 47 touch src/.
- State docs: LESSONS 868 KB, SESSION-LOG 1.88 MB, HANDOFF-ARCHIVE 2.51 MB (~1.3M tokens) — QC-2 "read everything"
  cannot be obeyed for them. Three sessions once claimed the same ADR number (ADR-0547).
- Rules inventory (Sonnet sweep, lead spot-checked): 114 rules; 33 prose-only, 31 skill-text, 15 lead-rulings,
  4 user-preference, 13 CI-job, 11 CI-test, 4 session-hook, 3 git-hook; 62 pinned by nothing. 15 conflicts, e.g.
  CLAUDE.md's `node --check src/.../static/*.js` is a false green (REPRODUCED: two files, syntax error in the 2nd -> exit 0;
  that file alone -> exit 1); qc-checker runs `ruff check src/ tests/` while CI runs `ruff check .`; CLAUDE.md/steward say
  the OPERATOR merges while memory says the lead merges; NEXT-LEAD-PROMPT reading list names R-27..R-48, file holds ..R-53;
  "full gate before every commit" (statics ~27 min + suite 1:23:52 + 1:17:01 locally) vs the stop hook forcing a push.
- Idle compaction (docs: default on; fires after ~1 h idle when context >= 200k; next message sends a summary instead of
  re-sending the whole conversation after the 1-h cache expires) fired twice here (451,931 and 446,340 tokens). The token
  guardian recorded the first as a MEASURED wall (451,722) -> false TRIP at 91%; get_session's real threshold was 901,600.
  Earlier the meter's WARN_85 led the lead to push without the whole suite. On 2026-12-03 it under-warned (assumed 920k,
  real 357k with the 400k default window). /autocompact writes only the container's user settings, so each new session
  starts at the 400k default; docs say cloud sessions should commit modelSettings to .claude/settings.json.
- Model evidence: no record shows the strongest model catching what a cheaper one missed; the D2a product catch was Opus.

## Items (yes/no)
1 MODEL ROUTING (sets every workflow script's per-agent model):
  lead: Opus 5.5 (Ultracode when fanning out); builders, first verifier, plan attackers: Opus high;
  the ONE independent second verifier: Fable high ONLY on stages that compute numbers (engine/CPM/slack/Stage E),
  else Opus high; fix-of-TEETH/TEXT, re-verify of a fix diff, inventories, log/suite reading, doc chores: Sonnet 5.5 high.
  Amend CLAUDE.md's model protocol (ADR-0240 is the operator's own directive -> operator yes needed).
  Est. -40% on this session's mix (assumes the same token count per agent — UNVERIFIED).
2 VERIFY-LOOP CAP + MUTANT REALISM: per verifier: 1 verify -> 1 fix -> 1 re-verify scoped to the fix diff (same for the one
  second verifier). After that, TEETH/TEXT survivors go to a backlog note for Stage E, not another round; only a PRODUCT /
  LAW 1 / LAW 2 finding reopens the stage. A surviving mutant counts only if it is a plausible one-edit regression
  (dropped clause, wrong variable, off-by-one, swapped operator), not a rewrite built to dodge the test.
  Est. -29% of this session's spend; would have lost 0 of the product defects found in sessions 9-12.
3 NEXT-SESSION CARD: docs/STATE/NEXT-SESSION-CARD.md (<= 10 lines: model, effort/Ultracode, why, what the session does,
  rough cost), rewritten at every session close, repeated as the first lines of the session's last message; a test pins it.
4 1M CONTEXT WINDOW BY DEFAULT: commit modelSettings {opus-5-5, fable-5-2, sonnet-5-5: autoCompactWindow 1,000,000} to
  .claude/settings.json (docs: the documented cloud path; single-repo sessions only). Cost: lead is ~2% of spend.
5 IDLE COMPACTION: keep ON (no change) — it is saving a full re-send after the cache expires; the harm seen was the meter's.
6 TOKEN GUARDIAN: stop running it on every turn in cloud sessions (operator edits one line of their preferences); use
  get_session's context_usage / autocompact_state instead; optionally I ship a fixed token_audit.py (ignores idle
  compactions, reads the committed window) for local use.
7 GATE REALISM: replace "full gate before every commit" with: statics + the touched tests before each commit; the WHOLE suite
  once per stage join (it caught a real LAW-1 log leak once, 2026-08-03h); CI on every push; never call it green until CI is.
  Fix the `node --check` false green (per-file loop) in CLAUDE.md.
8 STATE-DOC DIET: one ADR per merged PR (not per decision); LESSONS: one <= 10-line entry per session; archive SESSION-LOG /
  HANDOFF-ARCHIVE / LESSONS Part VIII by month; QC-2 reworded to "read everything the change touches + HANDOFF; SEARCH the
  logs, never read them whole".
9 RULE-TEXT CLEANUP PR: fix the 15 conflicts/stale counts (node --check, qc-checker ruff scope, CI check counts in
  session-close/steward, who merges, R-48 vs R-53 reading list, tests/README vs ADR-0152).
10 INSTALLERS OFF THE PER-COMMIT PATH (separate PR after 2.5 ships, needs an ADR superseding part of ADR-0148): keep the
  stale-installer guarantee, but build installers in a release step / CI artifact instead of committing 29 MB per src commit.
11 AGENT SIZING: brief each agent for <= ~60 turns of work with on-disk checkpoints (restart re-runs cost 13.7%).

## Session model choices from here
- rest of A178 (G5 join, G6 Pe build): Opus 5.5, Ultracode.
- Stage E (numbers / LAW 1, ruling 16, ZF-09, slack numbers): Fable 5.2 high, Ultracode, after Thu 2026-12-10 12:00 AM ET.
- Stage F (version bump, ADR, handoff, installers, docs): Opus 5.5 medium/high, Ultracode off (Sonnet 5.5 as a trial).
- PR watching / status questions / log reading: Sonnet 5.5, Ultracode off.
- CPM/engine/parity work or a disputed finding: Fable 5.2 high (max only when a measured gain justifies it).
