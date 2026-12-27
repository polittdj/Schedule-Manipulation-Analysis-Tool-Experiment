# S17-lead — session 17 (lead A183, Opus 5.5, Ultracode on), started 2026-12-11 15:38Z — the lead's running notes (WORKING FILE)
Times UTC; ET to the operator. Testimony for the next lead: the tree and the API are the truth.

## 15:38Z-16:00Z — start
- Read: NEXT-LEAD-PROMPT (session16), LEAD-RULINGS-A182 whole, S16-lead whole, CLAUDE.md. get_session: max_tokens 1,000,000.
- Repo attached with push at the operator's word (~15:47Z; the first push attach was refused by auto mode until they said yes).
- R-137 (ground), R-138 (the operator's Java: Zulu 22 is found by the install-root scan; simulated red/green) written.
- $B re-made: symlinks for the old S paths; notes / hot / lanes / briefs / wip copied from session16; wt/b738 at daee665;
  wt/HOT = a6e81648 + HOT patches (clean). Playwright 1.63.0; chrome_kwargs -> headless shell 158.0.8127.88.
- LAUNCHED: lane CONV design (wf_c2510eb8-253: CONV-D -> CONV-A -> CONV-F, Opus; brief lanes/CONV.md) and the hotfix
  close-out (wf_c59547d4-9fd: HOT-CLOSE -> HOT-CLOSE-REVIEW, Opus; brief lanes/HOTCLOSE.md). Script: briefs/lane-chain-s17.js.
- NOT PUSHED: session17 notes wait for CI #2245 on daee665 to finish (a push to #738 cancels it).
- 16:25Z (date -u): CONV design chain DONE (D/A/F); R-139 ruled Q1-Q13 (Q8 raised: operator told now); wt/CONV at daee665; build chain wf_f553fd74-62a (CONV-B -> CONV-V1) launched. Operator asked: discard TEST-build decks; which POLARIS they run; any .mpp from MS Project 2007 or older.
- 16:48Z: hotfix close-out DONE (HOT-CLOSE, HOT-CLOSE-REVIEW F1 -> R-140 by the lead, test-only); 4fd25cc pushed on claude/gallant-carson-8qzjsc; draft PR #759 opened (REST; GraphQL refused); subscribed. Merge waits for CI green. CONV build chain (wf_f553fd74-62a) running.
- 17:04Z: #759 print-marking RED on CfT 160 (2 twins) -> R-141; f00e225 pushed (module 89 passed here, twins red by name on 3 broken checkers). R-142 recorded (operator: LODESTAR first; no old .mpp; cleanup prompt written).
- 17:42Z: CONV-B DONE, CONV-V1 FINDINGS -> R-143; loop-1 chain wf_07c4a10f-e8f (FIX1 -> RV1 -> V2) running. BACKUP branch claude/a183-backup (4470634, no PR, no CI trigger): notes + CONV patches.
- 19:15Z: CONV loop 1 closed (FIX1, RV1 PASS); CONV-V2 0 PRODUCT -> R-146; loop-2 chain wf_70746940-c2a (FIX2 -> RV2). #738 CI #2245 GREEN. R-145: operator OK to merge #759 when green (a8311e8).
- 20:04Z: #759 MERGED (ad6bfebe; R-145). main merged into #738 (installers regenerated from the merged tree); session17 notes committed on #738.
- 20:32Z: CONV loops closed (R-147, lead's X3/X1 tests); carry-in staged on wt/b738 (pyz d232942e…); CONV-CR + CONV-OP running in parallel.
- 20:40Z: CONV-CR CLEAN, CONV-OP PASS (lead looked at the card and notice screenshots); carry-in committed; TEST bundle committed under session17/test-build/.
- 21:41Z: #738 browser job RED (32 deck print tests) -> R-149 (the merge, measured red/green); JOIN chain wf_9bb53d42-1b5 (JOIN-FIX -> JOIN-RV) in wt/JOIN. The TEST bundle is NOT affected: base.css is not a LODESTAR archive member (the merge left LODESTAR.pyz byte-identical).
- 23:45Z: R-150 race fix + R-151 JOIN (A) committed on #738; notes refreshed; pushed.
- 12:47Z: #738 ALL GREEN on 72f02dd after the repo went public (R-155). NEXT-LEAD-PROMPT written.
- 14:17Z: lane RS done and carried (R-162).
- 14:18Z: LESSONS-LEARNED Part VIII: three 2026-12-12 entries; the card's header final. Session's hand-off.
