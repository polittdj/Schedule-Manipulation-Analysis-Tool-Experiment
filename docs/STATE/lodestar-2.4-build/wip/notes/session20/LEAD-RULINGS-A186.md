# LEAD-RULINGS-A186 — session 20 (lead A186), 2026-12-17 UTC. Wins over every brief of this session.
(R-1 … R-187 stand except where this says otherwise. Times are UTC, from `date -u`.)

## R-188 (21:05Z) — session 20's ground, measured; ROUND 2 re-run whole
- `get_session` (20:57Z): configured model claude-opus-5-5, SERVED claude-fable-5-2 (`user_switched_model`), effort medium,
  ultracode ON, context max 1,000,000 (autocompact threshold 901,600, source "settings"); rate_limit_info seven_day "allowed".
  The session was created 20:55:52Z — the same minute as A185's hand-off.
- NEW CONTAINER: A185's round-2 trees and scratch are gone; no round-2 RETURN reached session19/lane-notes/ (only ICON-B.md's
  two start lines). So ALL of round 2 is re-run from S19-ROUND2.md (wf_81b792cb-f9b, launched 21:04Z).
- Rebuilt: /home/user/b738 = #738's branch @ 6c9e0d1 (worktree); $B = /tmp/claude-0/s/633146967856/scratchpad/build (the
  briefs' old $B path symlinked to it); $B/wt/{PB,R12,DD} = f197e16 + session19/wip/*-build-on-f197e16.patch — each applied
  CLEAN (17 / 14 / 18 files); $B/wt/ICON = 8771201d. Editable install from /home/user/b738; python playwright 1.63.0 driving
  chromium 158.0.8127.88 (launch proven); Python 3.10.20 (uv); mypy 2.3.1; ruff 0.16.10; JDK 21; pdfdetach present.
- Routing (ADR-0564), as R-187: ICON-B / ICON-V Opus high; P-FIX4 Sonnet, P-RV4 Opus high; DD-FIX1 Sonnet, DD-RV1 Opus high,
  DD-V2 FABLE high; R12-FIX3 Opus high, R12-V2 FABLE high. Two agents at a time on this machine (4 CPUs).
