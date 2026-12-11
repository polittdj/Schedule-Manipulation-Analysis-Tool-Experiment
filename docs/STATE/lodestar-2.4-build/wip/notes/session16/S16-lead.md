# S16-lead — session 16 (lead A182, Fable 5.2, Ultracode on), started 2026-12-10 23:52Z — the lead's running notes (WORKING FILE)

Times are UTC, each from `date -u` in the command that wrote it; ET in anything said to the operator. Testimony for the next lead:
the tree and the API are the truth.

## 23:52Z-00:06Z — start: the card's two actions, the merge of main, the lanes re-made, four chains launched
- THE CARD'S MEASUREMENT: `get_session` at 23:52Z, BEFORE the operator's `/autocompact 1m`: `context_usage.max_tokens` 1,000,000
  (no `autocompact_state` reported yet; the container's own `~/.claude/settings.json` did not exist). ADR-0567's repo entry WON.
  After the command (~23:53Z): threshold 901,600, effective_window 980,000, source "settings". The meter (token_audit.py, run from
  the scratchpad, never copied into a checkout): 164,793 of 920,000 = 17.9 % at the first reading (ceiling ASSUMED, not measured).
  `rate_limit_info`: `seven_day_overage_included` / `allowed_warning`, resets 2026-12-17 05:00Z — the percentage is the operator's
  to say (asked).
- THIS SESSION'S OWN BRANCH is `claude/gallant-carson-8qzjsc` (at main a6e81648, untouched): it is for the POLARIS hotfix
  (R-104). The build stays on `claude/nice-fermi-vwsjau` (#738), worktree `/home/user/wt/b738`; the main checkout is never built in.
- READ THROUGH THE API (~23:54Z): main a6e81648 CI #2231 success. #738: `mergeable_state` "dirty" since #758 merged — which is why
  NO pull_request run existed for any head after 1bd831ae. CI #2230 (1bd831ae): seven jobs green, "lodestar on Python 3.10
  (macos-latest)" cancelled by GitHub with no step and no runner, `check` skipped. Not re-run (the head has moved; the operator's
  standing OK covers one re-run of such a job on a CURRENT head).
- THE MERGE OF MAIN INTO #738: 0f800349 (committed 23:56Z, pushed right after). One conflict (LESSONS-LEARNED: main's 2026-12-10
  entry, then this branch's 2026-12-09 entries); state-docs tests 24 passed; ruff clean; the archive current (1,848,003 bytes).
  CORRECTION: the merge commit's message says main's run was read "23:58Z"; it was read about 23:54Z (a time written from memory —
  A181's lesson, repeated once by A182).
  CI #2232 on 0f800349: in progress at 00:05Z; installer-smoke #941: success.
- THIS MACHINE (a new container): S = `/tmp/claude-0/s/194192913051/scratchpad`, B = `$S/build` (notes, lanes, wt/SPL, wt/LS, wt/LX,
  wt/HOT, scratch). `/tmp/claude-0/s/563901153162/scratchpad` is a symlink to S, so paths inside A181's notes resolve. Set-up:
  `pip install -e '.[dev,browser]'` (from the main checkout), playwright 1.63.0, uv python 3.10.20; Java 21, LibreOffice, poppler,
  xvfb-run present; 4 cores, 15 GB.
- THE LANE TREES: each patch of `session15/wip/` applied clean with `git apply --index` at its own head (SPL e0a0c215: 11 files;
  LS 1bd831ae: 13; LX 2c32671f: 11). GONE: every A181 agent's scratch and the operator's own .mpp (R-101).
- READ BY THE LEAD: NEXT-LEAD-PROMPT, LEAD-RULINGS-A181 whole, S15-lead whole, both lane briefs, every lane RETURN (LS-FIX1,
  LS-RV1, LX-FIX1, LX-RV1 — the four A181 had not read: all "lead_ruling_needed: none", LS-RV1 PASS, LX-RV1 PASS), SPL-V1-RETURN,
  SPL-FIX1.md, LX-V2.md, DESIGN-P-v2 section 1. Rulings R-101 … R-104 written (`LEAD-RULINGS-A182.md`).
- LAUNCHED (one workflow per chain; each stops on a `lead_ruling_needed`; returns are terse):
  * C' — `lane-chain-s16` run wf_aaaabf01-7b6, lane SPL from FIX1 (a successor finishes the R-99 fix under R-102) -> RV1 (Opus;
    its own implementation of L1's words; V1's mutants re-created from their descriptions) -> V2 (Fable) -> FIX2 -> RV2.
  * lane S — the same script, run wf_debc2bb7-74c, from V2 (Fable; R-103's measurement in its lens) -> FIX2 -> RV2.
  * lane X — the same script, run wf_0ad4a70f-e4d, from V2 (Fable; a successor of the stopped one) -> FIX2 -> RV2.
  * POLARIS hotfix — `polaris-print-hotfix-design` run wf_5b7177ff-c17 (Opus designer measures the defect red on main in the
    real dialog and designs from measured candidates -> Opus attacker -> fold; nothing built; the lead rules before any build).
  The scripts and this session's common brief are in `session16/briefs/`; the C' lane brief (new) in `session16/lanes/SPL.md`.
- ASKED OF THE OPERATOR (00:06Z, in chat, numbered, each with its default): their weekly Fable percentage; their .mpp again (it
  died with the container); may a restored file ever LOWER the session's marking (default: never).
