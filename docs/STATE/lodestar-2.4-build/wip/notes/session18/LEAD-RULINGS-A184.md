# LEAD-RULINGS-A184 — session 18 (lead A184, Opus 5.5, Ultracode on), 2026-12-12 UTC. Wins over every brief of this session.
(R-1 … R-162 of A176 … A183 stand except where this says otherwise. Times are UTC, from `date -u`.)

## R-163 (14:51Z) — session 18's ground: a NEW container; what was measured at its start
- `get_session`: model claude-opus-5-5, effort_level "max" (the card asked high: the session runs at max), ultracode ON,
  `context_usage.max_tokens` 1,000,000. FABLE IS SPENT until 2026-12-17 05:00Z (R-128 / R-137): every agent Opus 5.5
  (Sonnet for chores); ADR-0564's Fable verifier is NOT met on any step of this session — each ADR says so in words.
- `add_repo` (access "push") answered `already_present` (not refused). Push to #738's branch is proved only by the first push.
- MAIN = ad6bfebe (#759, ADR-0568, v1.0.319). #738 head 35bb85e (lane RS 2a9e2f7 + notes + LESSONS entries); its CI #2258
  (run 48984650213) IN PROGRESS at 14:51Z: cui-guard, print-marking, lodestar-3.10 x3 green; test 3.11 / 3.13, browser, floor
  running; installer-smoke #967 success. CI #2256 (16e742d) and #2257 (16b9496) were CANCELLED by later pushes, so #2258 is
  lane RS's FIRST full run. No push to #738 until it ends (a push cancels it).
- Open PRs besides #738: #748, #750, #751, #752, #753 (POLARIS, December 4-5; POLARIS is paused — R-142). None is touched.
- THE TREES: S = `/tmp/claude-0/s/670510468272/scratchpad`, B = `$S/build`, `wt/b738` = #738's head 35bb85e (detached).
  Every earlier session's scratch is GONE (new container).

## R-164 (14:52Z) — THE OPERATOR: delete the backup branch `claude/a183-backup` ("You delete it", typed ~14:50Z)
- MEASURED BEFORE DELETING (the card said "it mirrors the notes; it can be deleted once this card is read" — testimony): the
  backup (4531f06, 4 commits forked from daee665, NOT an ancestor of #738) changed 37 files; on #738's head 35bb85e 27 are
  byte-identical, 4 are strict supersets (only lines added on #738: LEAD-RULINGS-A183, S17-lead, lanes/JOIN.md, notes/CONV-V2.md),
  and SIX PIECES EXISTED ONLY ON THE BACKUP: notes/CONV-FIX2.md, CONV-FIX2-RETURN.md, CONV-RV2.md, CONV-RV2-RETURN.md (lane CONV's
  loop 2 — R-146 / R-147 cite them by name), wip/CONV-final.patch (90,861 bytes, text only, 7 src/test files), and lanes/CONV.md's
  21-line CARRY-IN section (the CONV-CR / CONV-OP briefs; #738's copy = the backup's minus those lines). The card's claim was FALSE
  for these six; deleting first would have destroyed them.
- RULED: the six are carried onto #738 byte for byte (blob hashes equal to the backup's), pushed after CI #2258 ends; the lead
  then re-runs the 37-file comparison against the PUSHED head (0 missing, 0 lines lost) and only then deletes the backup.

## R-165 (14:52Z) — THE OPERATOR: "Let me know when we have a newer build to replace it" (their Desktop LODESTAR shortcut)
- Their Desktop "LODESTAR" shortcut starts the SECOND TEST build (LODESTAR-2.5.0-TEST-CONV, R-158) until a newer one replaces it.
- OWED: when a newer build exists (the next TEST build carries lane RS, R-162; or the 2.5.0 release), the lead TELLS the operator
  in plain words, with the PowerShell steps, that it replaces the shortcut's build. Every hand-off carries this until done.
