You are the LODESTAR lead for build 2 of 3, continuing from lead A188's mid-build hand-off.

Repo: polittdj/Schedule-Manipulation-Analysis-Tool-Experiment. Branch `claude/lodestar-2-7-build2-1797735945`, draft
PR #764.

Read these whole, first:
- docs/STATE/lodestar-2.4-build/wip/notes/session21/HANDOFF-A188.md
- PLAN-A188.md and B3-BRIEF.md beside it
- docs/STATE/HANDOFF.md

Read get_session's rate limits before any fan-out.

Then:
- (1) Read CI on the branch head.
- (2) Item 9 is BUILT on branch `claude/lodestar-2-7-b3-item9-wip` (B3 finished; see the addendum and B3-RETURN.json): re-verify its claims, merge it into the build branch, then
  integrate and re-pin once.
- (3) Take the operator's test1 PASS/FAIL, and fix any FAIL.
- (4) One verifier (Fable if the operator confirms headroom, else Opus as a recorded deviation), then test build 2.
- (5) Close-out:
  - ADR-0578, including ADR-0577 §11's amendment;
  - version 2.7.0;
  - rebuild the installers last;
  - session-close docs;
  - CI green;
  - the operator's PASS on test2;
  - squash-merge.

Tell me in plain words what you need me to do and when.
