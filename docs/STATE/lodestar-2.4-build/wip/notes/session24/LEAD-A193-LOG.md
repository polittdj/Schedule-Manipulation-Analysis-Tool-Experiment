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
- **R-A193-15** `LABEL_F` stays 0.60. At 0.66 the tails of y, p, q, g and j inside a bar are cut at the bar's lower edge (seen in the pictures); the gain (75 tasks 7.0 pt against 6.0) is not worth it.
- **R-A193-16** The page's line is the exports' colour in Bright and print (`--lane-divider: #5B6675` = `pptx._MUTED`, screen = export); the dark views take `var(--text-muted)`. `--text-muted` is #536276 in
  Bright, so the plan's "the page's --text-muted" was wrong.
- **R-A193-17** A short piece gets the floor every bar has, 3 pt, not 1.5 pt (plan rule 6 changed): a one-day piece then looks like a one-day task on the same slide. Taken from the WIDER gap beside it; every
  gap keeps max(1 pt, half its true width); no gap closes; the task's start and finish never move. The builder measures it on L, L2 and Hard_File as the attacker did for 1.5 pt.
- **R-A193-18** Text on a split bar, in this order: a piece that holds it whole, beside the bar, a gap that holds it whole (measured as OUTSIDE text; the dots broken under it), rows of its own. A complete split
  bar's check stands beside the bar or, as today's last resort, wholly on one piece.
- **R-A193-19** Compare: a text may use the part of a gap that is clear of the prior ghost (as in picture d). The dots run through a ghost's outline: both are true.
- **R-A193-20** The mock-up (pictures/*.py.txt) is a sketch, not the build: only the page painter, Bright view. PowerPoint, PDF, print and the dark views are still to be drawn and looked at.

## Step 1, pictures (2026-12-23)
- Five sheets from a scratch copy by the real server and page painter; an independent checker re-measured every bar, piece, gap, shading end, order, line and caption: no picture false (PICTURES-REPORT.json).
- main's CI: the macOS job passed on its one re-run.
