# Rules & process audit — 2026-12-08 (session A178, lead on Opus 5.5)

Asked by the operator at about 6:30 AM ET: are the rules, checks, stops and the token guardian paying for themselves;
which model per session; should `/autocompact` always be 1M; turn idle compaction off if it hurts.
Method: measured this session's 70 helper-agent transcripts and the lead transcript (`measure.py`, in the scratchpad);
a Sonnet rules inventory and an Opus history-evidence sweep (each claim with path:line; the lead re-checked the key
quotes); then an Opus critic attacked the draft (QC-3). What fell is listed at the end.

## Units — read this first
Dollar figures are API list-price equivalents (Opus 5.5 $4 in / $20 out / $0.20 cache read; Fable 5.2 $8 / $40 / $0.20;
Sonnet 5.5 $2 / $10 / $0.10; cache write 1.25x input). The operator's plan has two weekly meters (Fable-only and overall,
memory note of 2026-12-05). The session cannot see them. A change that only moves work to a cheaper model saves $ and
Fable-meter use, but may save nothing on a meter that counts raw tokens (UNVERIFIED which way the overall meter counts).

## What was measured (2026-12-07 18:34Z .. 2026-12-08 11:31Z)
- Helper agents: about 96% of tokens and $; the lead about 3.6% of $ (143 turns).
- Agent spend by role: verify about 38%, fix about 25%, plan attack (draft/ATK/CRITIC) 18%, build 18%.
- Agent spend by model: 43 Fable agents = 75% of $ (60% of tokens); 27 Opus agents = 25%.
- Product defects by round. This session: 28 verifier runs found 2 PRODUCT defects, both in one first-round
  verify (Pj-v1, on Fable). Sessions 10–12 (about 53 verify returns): every wrong-output defect came from a first-round
  verify (Pj-v1, Pa-v1) or from the first pass of the one independent second verifier (D2a-v2-A, on Opus high: a
  ZeroDivisionError that the lead's line-by-line read, the first verifier and the fixer all missed). No re-verify round
  (-r1/-r2/-r3) found a wrong-output defect. That is n of about 4–5, a small sample. Re-verify rounds DID find
  LAW-1 test gaps twice (Ps-v1-r1, Pj-v1-r1) and test-oracle defects.
  - CORRECTED 2026-12-08 ~14:40Z, after G5 ended: a re-verify round DID find a PRODUCT defect. Pj-v2-r1 (the second
    verifier's re-verify) found that at K = 1 full screen no longer matched H5. A FIX had introduced it (fix-v1-r1's
    unscoped `max-width:none`), and the fix RECORDED the change instead of escalating it. Pj-v2 had flagged it as a
    "FINDING for the lead" 80 minutes earlier, inside the running workflow, where nothing stopped for it. Four verify
    rounds saw it as a record. See item 2's amendment.
- Ps: 102 product lines. 16 agents, $133, about 9 verify rounds counting PsX2, 0 product defects. The product stayed
  right through six verifies (LESSONS-LEARNED.md:462-464).
- Cache expiry inside agents: 37 full cache re-writes (each over 60k tokens) came after more than 5 minutes of silence
  (median 405 s): the 5-minute prompt cache expired during long blocking test runs. Cost $101, about 14% of agent $.
- Agents re-run after container restarts: $78 (11%). After Fable weekly-limit kills: $19 (3%). Fable's weekly limit
  also stopped six agents on 2026-12-04.
- Repo (a shallow clone): installer blobs are 1,167 MB of 1,447 MB of history (81%). Nine 3.2 MB scripts are re-written on
  every src commit (41 commits). ADR-0148's lockstep test exists for a real incident (a stale installer shipped old JS).
- CI on this branch: 69 runs — 5 green, 20 red, 44 cancelled. Most reds had several causes (stale installers AND
  strict-Ask reds AND others). The last 4 runs are green.
- Rules: 114 found. 33 prose-only, 31 skill text, 15 lead rulings, 4 operator preferences, 13 CI jobs, 11 CI tests,
  4 session hooks, 3 git hooks. 16 conflict with each other or are stale.
  - Example: CLAUDE.md's `node --check …/*.js` is a false green. Reproduced: two files with a syntax error in the
    second exit 0; the second file alone exits 1. It is already a strict xfail, A0923-TST-001.
  - Several rules cannot be obeyed as written:
    - QC-2 "read everything" vs logs of about 5.3 MB.
    - "Full gate before every commit" vs statics of about 27 min, a local suite of about 2 h 41 m, and the stop hook's
      push each turn.
- Idle compaction fired twice: at 451,931 and 446,340 tokens, after about 1 hour idle, the second one after
  `/autocompact 1m`.
  - Each time the lead's working context dropped to about 35k.
  - Each time three of the harness's own SessionStart:compact hooks failed (exit 126).
  - The project's SessionStart hook has no `compact` matcher, so HANDOFF is not re-injected after a compaction.
  - The token guardian recorded the first one as a MEASURED wall (451,722) and called a false TRIP; the real threshold
    was 901,600.
  - What it saved: about $2–4 per idle wake-up (about 0.6% of the session).
- `/autocompact 1m` is written only to the container's user settings, so every new session starts at the 400k default.
  The docs name committing `modelSettings` in `.claude/settings.json` as the cloud way.
- Stray file: `tests/web/test_onepager_source.py.orig` was committed in cd053506 (the lead's own Ps commit) and passed
  every verify round. It is to be deleted at the G5 join.

## Recommendations (the operator answers yes / no)
1. Model routing, set per agent in each workflow script:
   - Lead: Opus 5.5.
   - Builders, first verifier, plan attackers: Opus high.
   - The ONE second verifier: Fable high on stages that touch numbers OR LAW 1; otherwise Opus high.
   - Fixes that touch only TEXT or tests: Sonnet 5.5, under an anti-weakening check (no existing assert deleted or
     changed without a lead note; the verifier's red mutants must still go red).
   - Re-verify: Opus if the fix touches src/ or a LAW guard, else Sonnet.
   - Chores (inventories, log reading, docs): Sonnet.

   This amends ADR-0240 (the operator's directive). FIRST an A/B replay: Opus high on Pj-v1's brief against the pre-fix
   Pj tree must find both PRODUCT defects (about $10–30), or the first-verifier part falls.
   Estimated savings:
   - Fable meter: frees most of the 60% of agent tokens that ran on Fable.
   - $: about -43%.
   - A raw-token meter: about 0.
2. Verify-loop cap:
   - Per verifier: 1 verify, 1 fix, 1 re-verify.
   - The re-verify covers the fix diff AND re-runs the stage's LAW-1 / LAW-2 / numbers guards against the verifier's
     mutants.
   - A survivor of those guards reopens the stage like a PRODUCT finding.
   - Other TEETH/TEXT findings go to a costed backlog fixed once per stage in Stage E.
   - A survivor is dismissed only when shown equivalent or unreachable on real inputs.

   Saves about 13% (verify rounds avoided) to about 33% of agent $ (fix rounds deferred). Tokens: about -26%.

   AMENDED 2026-12-08 ~14:40Z (the G5 evidence above). Two more parts, or item 2 is unsafe:
   - A fixer that changes behaviour beyond its defect may not RECORD it. It returns STOP and names the change, and
     the lead rules.
   - Every workflow return gets a `lead_ruling_needed` field. The script stops that chain when the field is non-empty,
     and the lead answers before anything runs on.
   - Under the cap as first written, Pj would have shipped the K = 1 change unruled. Its first verifier's re-verify
     saw it only as a record.
3. Next-session card: 3–5 lines (model, effort, Ultracode on/off, why). Shown at the TOP of the kickoff prompt the operator
   copies, and as the last lines of each session's final message. No new test.
4. 1M window by default: commit `modelSettings` `autoCompactWindow: 1000000` for claude-opus-5-5 and claude-sonnet-5-5
   (Fable already defaults to 1M), plus a SessionStart `compact` matcher that re-runs `session_start.sh`. Helpers on the
   same model get it too; they cannot be separated.
5. Idle compaction: turn it OFF for this repo (`"idleCompaction": false` in `.claude/settings.json`).
   - Cost of turning it off: about 0.6% of $.
   - Harm it does today: it throws away the lead's working context while the lead waits on helpers.
   - The quality effect either way is UNVERIFIED.
6. Token guardian: stop the every-turn run in cloud sessions. The operator edits one line of their preferences; the lead
   reads `get_session` (the smaller of `max_tokens` and the autocompact threshold) at start and after long waits.
7. Gate realism:
   - Each commit: statics plus the touched tests.
   - Once per stage join: the whole suite, in CI or chunked in the background with results on disk.
   - Never call anything green until CI is.
   - Fix `node --check` in CLAUDE.md AND steward/SKILL.md, and remove A0923-TST-001's strict xfail in the same commit.
8. Logs: one ADR per merged PR; archive SESSION-LOG / HANDOFF-ARCHIVE / LESSONS Part VIII by month, keeping the
   file names. Add one scoping sentence to QC-2 by ADR: "logs over 256 KB: search them; reading them whole is not
   required". Keep every pinned clause. The daily LESSONS rule is unchanged.
9. Rule-text cleanup PR:
   - Fix the 16 conflicts, removing each matching A0923 strict xfail in the same commit.
   - Delete the stray `.orig` file and add a guard that no `*.orig`/`*.rej` is tracked.
   - Write down who merges, as the operator says.
10. After 2.5 ships, by ADR: build the installers (and decide the same for LODESTAR.pyz) as release assets on a version
    tag instead of committing about 29 MB per src commit. Add a guard that main's version equals the newest asset's.
11. Agents never block more than about 4.5 minutes in one tool call. Long suites run in the background and are checked
    within 4 minutes, so the prompt cache stays warm. Saves about 14% of agent $; about 0 on a raw-token meter.

## Session model choices (pending items 1 and 3)
- Rest of A178 (G5 join, G6 Pe build): Opus 5.5, Ultracode.
- Stage E (numbers / LAW 1, ruling 16, ZF-09, slack numbers): Fable 5.2 high, Ultracode, after Thu 2026-12-10 12:00 AM ET
  (Fable's reset, read from get_session).
- Stage F (version bump, ADR, handoff, installers): Opus 5.5 high, Ultracode off.
- Watching a PR / status questions / reading logs: Sonnet 5.5. Any red check goes to Opus for diagnosis.
- CPM / engine / parity work or a disputed finding: Fable 5.2 high.

## What fell under attack (QC-3)
- "CI is red by construction from stale installers": wrong. Most reds had other causes too.
- "82% of commits are the state-doc ritual": wrong. 69 of the 72 docs-only commits are the build's working notes, the
  restart-recovery mechanism.
- "Second verifier on Fable only for numbers": the repo's rule and the operator's 2026-12-04 rule also cover LAW 1.
- "-40% from routing" stated as a meter saving: it is a $ / Fable-meter saving, not a raw-token one.
- "Cap rounds loses nothing": a re-verify found a LAW-1 test gap OUTSIDE the fix diff (Ps-v1-r1), so the cap now
  re-runs the LAW and numbers guards.
- "A new NEXT-SESSION-CARD.md file pinned by a test": it would not be read. The card goes where the operator already
  looks.
- "Agent turn cap": restarts kill agents at fixed times whatever their size; on-disk checkpoints are what save money.
- "Keep idle compaction on": its saving is about 0.6% and it drops the lead's context. Reversed to OFF.
- Sizes: the Ps test file is 1,619 lines, not 744 (744 was the stray `.orig`); the lead is 3.6% of $, not 2–3%;
  16 conflicts, not 15; session 9 has no RETURN files, so the sample is sessions 10–12.
