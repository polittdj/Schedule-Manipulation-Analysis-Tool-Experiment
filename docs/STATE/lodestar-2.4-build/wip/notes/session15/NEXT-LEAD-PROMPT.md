# NEXT SESSION CARD (ADR-0564 decision 3) — pick these BEFORE you start the session
- STAGE E, continued: MODEL Fable 5.2 · EFFORT high · Ultracode ON. Type `/autocompact 1m` FIRST (a new session starts at a
  400k window; A181 lost an hour of room to that).
- WHY: stage E is the one check of every NUMBERS and LAW 1 line — the strongest model's job (R-48, R-76).

# STATE AT 2026-12-10 19:39Z (A181's hand-off, kept current) — THIS BLOCK WINS over session14's block

- NOTHING BUT NOTES has changed on #738 since A180: head c664873d = b8ac3528's code + `wip/notes/session15/`. main is 54c5c962
  (CI #2214, installer-smoke #925: success). #738 at b8ac3528: CI #2215, installer-smoke #926: success. READ c664873d's CI FIRST.
- THE OPERATOR, 2026-12-10 ~9:45 AM ET, on ruling 16 (the finish variance / delta basis): "Don't do this now." -> R-74: it is
  NOT in 2.5.0; nothing of it is built; stage F's ADR and README say so. Do not ask again.
- STAGE E, where it stands (rulings R-74 … R-76 in `session15/LEAD-RULINGS-A181.md`, read WHOLE):
  1. DONE — the inventory: 2,516 raw lines from 215 files (`session15/inv/*.jsonl`), coverage-checked (`inv/coverage.out`).
  2. DONE — the work-list, attacked and folded: `session15/worklist/worklist.json` + `STAGE-E-WORKLIST.md` (1 MB: read it through
     an agent or by area with python, never whole). 21 check areas E-01 … E-21 = 335 canonical NUMBERS / LAW 1 lines; the other
     lists (ATTACK 306, UNVER 282, BACKLOG 242, RECORD 134 = 17 questions, STAGEF 138, ZF09 35, SLACK 34) sit beside them.
  3. DONE — the re-check: 21 of 21 areas, 26 Fable agents (R-91): 306 HOLD, 11 FAIL, 9 MOOT, 9 UNVERIFIED; NINE PRODUCT
     findings, all confirmed (LAW 1: E-04-F1, E-07-F1, E-08-F1, E-14-F1, E-14-F2; LAW 2: R-80, E-08-F2, E-11-F1, E-11-F2). The
     slack numbers on the real pair and ZF-09 are RIGHT. Every verifier's files are in `session15/verify/`.
  4. THE FIX ROUND, in lanes with disjoint files (R-89, R-91; briefs in `session15/lanes/`, the generic script
     `briefs/fix-lane-wf_bb502484-80c.js`): C' (S0 + S1 + C2A: a stopped task is unshaded — R-90), lane S (server, start-up,
     restore), lane X (the workbook's marking), lane P (print: design first, `briefs/lane-p-design-*.js`), lane R (reader and
     Compare labels) and DD (the data date) after C', the TEETH / TEXT backlog ONCE, last. EVERY LANE'S WORK IS UNCOMMITTED IN
     A181's CONTAINER until the lead carries it in: what `git log` on #738 does not show was NOT carried — rebuild that lane
     from its brief (a lane's patch is saved under `session15/wip/` if A181 handed over mid-lane).
     CARRY-IN ORDER IS A LAW 1 MATTER: lane X is never carried in before lane S (R-97's last bullet).
     PATCHES ARE THERE: `session15/wip/SPL.patch`, `LS.patch`, `LX.patch` (how to apply them, and which head each was cut
     from, is in S15-lead.md's last entries). Rulings R-90 … R-95 changed the lanes' briefs after four builder stops: the
     rulings file wins over every brief and every design.
  5. THEN stage F (R-48's order): LODESTAR 2.5.0's version bump, the installers, the README / USER-GUIDE lines R-52 (7) lists,
     the ADR (it says in words that ruling 16 is not in 2.5.0), the records, the 17 questions for the operator.
- THE OPERATOR'S ANSWERS TODAY (R-77, R-78; verbatim in LEAD-RULINGS-A181.md): LODESTAR's pages get the print guard — YES;
  the workbook's header / footer follow the session's marking — YES; the Spanish banner in its own POLARIS pull request after
  2.5.0 — YES; Chrome's translate offer off — YES; draw the gaps where work stopped (split tasks) — "YES", WHEN not said.
- R-80 (LAW 2): on a split task the head's shading runs across weeks the file records no work (the operator's own file; probe +
  independent check in `session15/operator-probe/`; the END is right on 8 of 8). 2.5.0 does NOT ship that. The design, its maps
  and its premise attacks are in `session15/splits/` (read DESIGN-v2.md if it exists, else DESIGN-OPTIONS.md + ATTACK-PA*.md).
  R-81: the oracles and the reader's worked segments start once the attack is folded; painters / record / Compare wait for the
  operator's answer on WHEN. Their file (Text4 = swimlane, Flag13 = include) is scratch-only: never committed.
- ANSWERED 12:50 PM ET (R-84, verbatim there): the work gaps are drawn LATER — 2.5.0 ships C' (a task with a stop before its
  done point is UNSHADED, the slide says so; R-83 holds the data rule, DESIGN-v2 in `session15/splits/`); a flagged summary
  stays IN; the data date starts at the file's own status date (Compare: the most recent version = the CURRENT role, the
  lead's reading, told to the operator); an .xml from MS Project is a FUTURE ask; Fable 5.2 goes into the repo's settings
  through its own pull request from main (branch `claude/quirky-bell-uuce65`).
- BUILD IN FLIGHT at 17:03Z: workflow `splits-s0-s1` in worktree `/tmp/claude-0/s/563901153162/scratchpad/build/wt/SPL`
  (uncommitted until the lead carries it in — if this container is gone, S0 / S1 are rebuilt from `briefs/splits-s0-s1-*.js`).
  After it: C2a (`_done_part` consults segments), DD (the data date's default), then stage E's fix round.
- PRODUCT findings waiting for their second verifier at 16:45Z: E-04-F1, E-07-F1, E-08-F1, E-08-F2 (R-79, R-82).
- THE OPERATOR WANTS AN EARLY TEST BUILD (R-87, verbatim there): when C' (S0 + S1 + C2A) has passed BOTH verify loops, carry
  it into #738, build a LABELLED test archive from a scratch copy (`briefs/mk_test_build.sh.txt`; dry-run done: 1,848,016
  bytes, 59 members), run it on their own file, LOOK, and hand it over as `session8/TEST-BUILD.md` did (PowerShell, one
  step at a time, a raw address at a pushed commit, the SHA-256). Then go on with the rest without waiting for them.
- THE DATA DATE (R-84 (3)) IS DESIGNED AND RULED, NOT BUILT: `session15/dd/DESIGN-DD-v2.md` + R-88 (L1 is NO: the record
  carries only the date the slide draws). Built AFTER C' is carried in, DD-a then DD-b, one worktree.
- PROCESS PULL REQUEST #758 (ADR-0567, branch `claude/quirky-bell-uuce65` @ 677ef504, draft, subscribed): Fable 5.2's 1M entry in
  `.claude/settings.json`. The lead merges it when CI is green on a head current with main; then #738 merges main (HANDOFF,
  SESSION-LOG, LESSONS, NEXT-SESSION-PROMPT: both sides kept). ADR 0567 is TAKEN; the build's own ADR takes the next free one.
- NOT ASKED YET: the 17 questions (`worklist.json` -> `record_questions`). Ask them in plain words, a few at a time.
- UNVERIFIED and staying so on this machine: a real Firefox / Safari print; any number whose only oracle is MS Project on the
  operator's machine.

# ENVIRONMENT — session14's block stands (`session14/NEXT-LEAD-PROMPT.md`), plus:
- A new container: `pip install -e '.[dev,browser]'` then `pip install 'playwright==1.63.0'`; `uv python install 3.10`.
- One worktree per agent, made by the lead, detached at the head; `PYTHONPATH=<tree>/src:<tree>/tests`.
- Do NOT subscribe to #738's GitHub events (one pair of notices costs ~40k tokens of the lead's window): read CI through the API.
- How to talk to the operator: begin with "YOU DO:" and the one thing they must do. Times in ET.
