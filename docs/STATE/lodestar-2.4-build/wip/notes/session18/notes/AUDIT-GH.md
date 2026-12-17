# AUDIT-GH (read-only) — written 2026-12-17 ~12:35Z (date -u)
1. main tip ad6bfeb (2026-12-11T20:01:49Z) "ADR-0568 ... v1.0.319 (#759)". No commit after it (gh api commits?sha=main&since=2026-12-11 -> only ad6bfeb). OK
2. #738: open, DRAFT, mergeable_state=unstable, head 64f5279c, title "WIP — do not merge: LODESTAR 2.5.0 ...". ahead 232 / behind 0 / ahead.
   Commits after 35bb85e: 2345414b 12-12 14:59Z (carry six backup pieces, [skip ci]); 495dc90c 17:57Z (design round outputs); 64f5279c 18:47Z (lane P built/first-verified). ALL notes-only (diff-tree: no file outside wip/notes/). git diff 35bb85e..head outside notes = empty.
   Runs since 12-12 (CI#/smoke#): CI 2260 @64f5279 pull_request completed FAILURE 18:48->20:10; smoke 969 @64f5279 success; CI 2259 @495dc90 cancelled; smoke 968 success; CI 2258 @35bb85e success (14:18->16:18); smoke 967 success; earlier ones 2253-2257 cancelled, smokes 963-966 success. No run since 12-12 20:10Z.
   CI 2260 jobs: FAIL test(3.11), test(3.13) both at step "Lint (ruff)" (E501 etc in notes/session18/lanep/dlg2/batteries/a6long.py — a notes .py now linted by whole-tree ruff); SKIPPED check (needs); success: lodestar py3.10 x3, cui-guard, print marking, browser, floor, windows, linux. Check-runs on head: 12 (same). Combined status: pending/0.
3. Open PRs: #753,#752,#751,#750 (draft, updated 12-04/05), #748 (non-draft, 12-04), #738 (12-12 18:46Z). Only #738 updated after 12-12 (and only on 12-12).
4. 24 branches total, 21 claude/*. Newest claude/*: nice-fermi-vwsjau 12-12. Others last 12-04 or older. NONE of a183-backup, awesome-mccarthy-llscho, exciting-hypatia-4xcjte, affectionate-lovelace-rmv8q5 exist on remote (affectionate-lovelace-rmv8q5 is only the local checkout's branch name). Other non-claude: feat/approved-gateway-backend, test/ch04-stability-oracle (Aug).
5. NEXT-LEAD-PROMPT claims:
 - MAIN ad6bfebe: TRUE. #738 code = 35bb85e: TRUE (empty diff outside notes). Later commits notes only: TRUE.
 - "CI #2258 ALL GREEN 12 of 12": TRUE for 35bb85e. BUT the card omits that CI 2260 on the CURRENT head FAILED (ruff) -> PROBLEM/omission.
 - LEAD-RULINGS-A184.md holds R-163..R-173: TRUE (headings R-163..R-173 present, no R-174).
 - Named files exist (S18-lead, A183/A182 rulings, P-B.patch at session18/wip/, P-BUILD.md, DESIGN-R-v2, ATTACK-R, R-proto-v2.patch, DESIGN-DD-v3, ATTACK-DD2, DD-v3.patch, notes/P-B*,P-V1*): TRUE.
 - P-B.patch 16 files, applies clean to ba09ff5: TRUE (16 diffs; git apply --check OK; also OK on head 64f5279). NB ba09ff5 is NOT an ancestor of #738 (pre-rewrite commit, same code; 2345414b is its rewritten twin).
 - Fable/weekly reset 2026-12-17 05:00Z: UNVERIFIABLE (not repo-checkable); it has passed (now 12:3xZ).
 - a183-backup "theirs to delete": now moot — branch absent on remote.
6. HANDOFF.md on #738 head = OLD: line 1 "# Handoff — 2026-12-11 (LAW 1, the POLARIS print hotfix ... ADR-0568 · v1.0.319)" — not session 18. Highest ADR 0568 on both #738 and main (no new ADR).
