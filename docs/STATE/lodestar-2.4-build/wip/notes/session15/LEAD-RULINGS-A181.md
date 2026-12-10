# LEAD-RULINGS-A181 — session 15 (lead A181, Fable 5.2), 2026-12-10. Wins over every brief of this session.
(A176 … A180's rulings R-1 … R-73 stand except where this says otherwise.)

## R-74 (14:30Z) — ruling 16 is NOT built inside stage E's re-check; it goes to the operator (the synthesizer's X-01)
- What the notes say (read by the lead, 14:25Z): CONTRACT.md :998 "The delta basis (the operator's ruling 16; NOT built before
  stage C — its plan is attacked first)"; nothing of it is in `src/` (grep: 0 hits); R-48 and session14's NEXT-LEAD-PROMPT list
  "ruling 16" after stage E's re-check; the operator, 2026-12-05 01:14Z (S7-lead.md :133): "I don't want to do the finish
  variance now. We can come back to that later."; NEXT-SESSION.md :182 read that as deferring only the MS Project check — an
  earlier lead's reading, not the operator's words; NEXT-SESSION.md :249: questions O3 and O5 are to be asked "before ruling 16 is
  built" and were never asked.
- RULED: stage E's CHECK AREAS hold only lines of what IS built at the head. No agent builds any part of ruling 16 (C3, C4, C7,
  C8, C9). The R16 list stays in the work-list, marked "awaits the operator". The operator is asked ONE question (build it in
  2.5.0, or 2.5.0 ships without it) together with O3 and O5; until they answer, the default is: not in 2.5.0, and stage F's ADR
  and README say so in words. WHY: building a NUMBERS feature on unanswered operator questions is the failure QC-3 names
  (a plan executed on an untested premise), and it is not the lead's to decide what the operator asked to leave for later.
- THE OPERATOR ANSWERED (typed in this session, 2026-12-10 ~14:45Z / 9:45 AM ET). Asked: "Should LODESTAR 2.5.0 include the
  'Finish minus a date you pick, in working days' column (your ruling 16, the finish variance) — or ship 2.5.0 without it and do
  it later?" Answer, verbatim: "Don't do this now." So ruling 16 is NOT in 2.5.0: nothing of it is built in stage E or stage F;
  O3 and O5 are not asked now; stage F's ADR and README say in words that the delta basis is not in 2.5.0 (later, if the
  operator asks). R-48's "ruling 16" item is CLOSED this way; X-01 is closed.

## R-75 (15:25Z) — stage C's built NUMBERS / LAW 1 lines ARE in stage E (the plan attacker's P-25)
- R-48 names "every NUMBERS / LAW 1 line G1-G6" only; stage C (the studio, the server's doors, the disk, the Java bridge) was built
  on Opus in sessions 7-8 BEFORE G1. Read by the lead: NEXT-SESSION.md :56-57 "Law 1 and the numbers get their Fable attack in stage
  E"; :132-134 "stage E (the Fable attack on Law 1 and the numbers; the re-check of everything Opus built)". No later passage
  withdraws either. RULED: IN — areas E-07 (the server's doors) and E-08 (disk, temp folders, the Java bridge) are launched with
  the rest, and the "stage-C built" lines of E-05 and E-11 are checked like any other.

## R-76 (15:25Z) — stage E's shape in this session
- ONE Fable verifier (effort high) per check area E-01 … E-21 of `worklist.json` (version 2, after the two attacks and the fold),
  each in its own detached worktree at the head, under `briefs/_BRIEF-E-VERIFY.md`: refute with an independent oracle, mutants
  only in copies, FIX NOTHING. An area whose verifier reports a PRODUCT finding gets a SECOND Fable verifier that tries to
  refute each such finding from scratch (ADR-0564: the one second verifier on a NUMBERS / LAW 1 stage). Fixes are NOT in this
  workflow: the lead reads the confirmed findings and rules on the fix round (which files, which model, one commit per round).
- E-21 ("process lines") is not a seam: its verifier says, line by line, which area's check covers it, or checks it.
- UNVERIFIED by construction (no agent may claim otherwise): a real Firefox / Safari print (only Chromium is on this machine);
  "right against MS Project" for any number whose only oracle is the operator's machine.
