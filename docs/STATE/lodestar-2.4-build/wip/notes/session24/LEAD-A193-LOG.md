# Lead A193 log (LODESTAR 2.9.0), started 2026-12-22
- Meter: 20 % at the start. `get_session`: 1,000,000 tokens, threshold 901,600. Session on Opus 5.6, effort extra high, Ultracode on (the operator's choice).
- Fable's week, the operator, 2026-12-22: "Fable is at 92% for the week and resets at 12:01am Thursday" (2026-12-24 05:01Z).
- `main`'s own CI for the 2.8.1 merge (`efa90cea`, run 51197620354): one job red, `lodestar on Python 3.10 (macos-latest)`, cancelled with 0 steps ("not acquired by Runner"), `check` skipped for
  it; every other job green. The same tree (`864763ed`) passed that job on PR #767's head. Re-run once, 2026-12-23 01:38Z, under the operator's standing OK of 2026-12-04.
- Plan mode: five read-only readers (READERS-A193.json; the test-inventory reader was lost to a container restart), then four attackers (PLAN-ATTACK-A193.json). 12 of the lead's assumptions fell. The
  operator approved PLAN-A193.md (ExitPlanMode), pictures first.
- Lead's own runs: slides and type size on the real files under three packings ("share a row where there is room" saved no slide on any); released 2.8.1 accepts its own format 4, refuses 8 by name,
  and silently drops `pieces` left in a format-4 record.
- 2026-12-23 01:3xZ: the container restarted; the scratchpad survived.

## Rulings (R-A193-N): PLAN-A193.md's rules 1 to 14 are R-A193-1 to 14
