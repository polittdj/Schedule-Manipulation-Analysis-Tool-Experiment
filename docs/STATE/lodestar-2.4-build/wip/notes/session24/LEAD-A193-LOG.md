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

## The operator's answers to the pictures (2026-12-23, verbatim)
"1. yes...but for long lists I don't care if you put two per row. 2. yes 3. yes 4. no"
(1 one task per row; 2 the grey line; 3 dotted splits; 4 a flagged summary bar may sit below its own tasks.)
- **R-A193-21 (replaces plan rule 2's "strictly one per row"; the operator's answer 1).** ONE item per row. Only when that needs more than one slide, or type under 7 pt, may TWO items share a row, and only if the deck
  then has fewer slides, or as many at a larger type. One choice per deck (`Deck.per_row`), both slides. The pattern: items in order; each goes to the first row at or after the last shared row that holds
  one item ending 4 pt before it begins, else to a new row. So each swimlane reads as one waterfall and a second to its right, both downward. Measured (pictures/rows.py.txt): 75 tasks 1 slide (strict 2),
  185 tasks 3 (4), 46 tasks 5.7 pt (5.0), 51 sample decks 65 slides (76). The lead's "sharing saved no slide" had tried one pattern only (sharing the LAST row); it was wrong as a general claim.
- **R-A193-22 (the operator's answer 4).** A flagged summary stands directly above the first of its OWN selected tasks in the same swimlane (outer summary above inner); every own task is on a lower row, shared rows
  included. All other items keep the finish order. Own tasks = descendants in the file's outline, through unselected levels. A summary with no selected task of its own there is ordered like any item.
  `OnePagerItem.parent`: the Unique ID of the nearest selected summary above it in its own file, "" for none; it travels in the record (builder 2) so a restored slide keeps the order.

## Stage 1 (order, sharing, summaries, the line), 2026-12-23: DONE at 800b4f40
- Attack on R-A193-21 / 22 first: both held with fixes. R-21's "as many at a larger type" applies only where one-per-row type is under 7 pt; summaries are looked up by (file, Unique ID), held back until their first own
  task, re-pointed before a date window cuts, and a REMOVED summary on Compare stands above the tasks it owned in PRIOR. All built.
- **Lead ran:** byte check, 1,015 cases, 5,075 cells, 0 differ from `efa90cea` with 2.8.1's rules put back; lead-order-check.py.txt (raw XML only, OutlineNumber): the operator's 18, and 46, 39, 75 and 185 tasks: 0 bad.
- Red by design until builder 2: 3 `test_lodestar_restore_api`, 2 `test_session_payload_schedule` (the record does not carry `parent`); the installer lockstep test until the close-out.
- **R-A193-23** `parent` travels as a list's own key (`parents`), written only where a list has one. It does not raise the format by itself: 2.8.1 drops it and draws its own order, nothing false. Builder 2 proves that on
  the released archive through every door; if any door refuses or misreads it, `parents` forces format 8 too.

## Stages 2 and 3 (splits as data, format 8, drawn), 2026-12-23: built at b4a747fb
- **Lead ran** on b4a747fb: byte check 1,015 cases, 5,075 cells, 0 differ from `efa90cea` with 2.8.1's rules put back; lead-order-check 0 bad on 18, 46, 39, 75 and 185 tasks; the operator's 18 drawn by the built
  program and looked at (as the approved picture; 6997's one-day piece now a bar's own 3 pt).
- Blind verifier of stages 1 and 2 (Opus, VERIFY-A193-opus1.json): order, sharing, the line, round trips and the released 2.8.1 hold; one PRODUCT finding (V1-1), five TEETH, two TEXT. Stage 3's own verifier is next.
- Builder 3a's deviation is confirmed: under a date window a date stands only at the bar's true end, or in the stop at the window's edge, never at another piece's end.
- **R-A193-24 (V1-1).** A schedule list carries `unread`: the Unique IDs of its selected tasks whose work records could not be read, written only where there are any (own Excel lines, a count). Like `parents` it does not
  raise the format. After any restore the page names those bars as it does live. The README limit goes.
- **R-A193-25 (V1-7).** The restored-stops sentence also asks PRIOR on Compare, wherever PRIOR's bars or ghosts are on the slide: "The prior dates on this slide were restored from a file that may not say where work stopped,
  so a stop that looks new may not be. Load the prior schedule to check." Both sides: one notice. The README limit goes.
- **R-A193-26** V1-2 to V1-6 are fixed now, tests and notes only, each red on its mutant.
- To tell the operator: on 60 made-up lists (10 to 199 tasks) 2.9.0 takes 95 slides against 75; 19 take more, none fewer; of the 41 others 34 have smaller type.

## Fix round, verifiers, test build 1 (2026-12-24, frozen at 47828691; zip at 7c1d4c8f)
- Opus, blind, on the drawn splits (VERIFY-A193-opus2.json): about 24,000 split bars and 680 split outlines read out of the pptx match the raw XML and MPXJ; page, pptx and pdf agree. V2-1 to V2-6 and V2-8 fixed
  (FIX-NOTES.md); V2-7 backlog. Re-verify (VERIFY-A193-opus3.json): no PRODUCT finding; V3-2 and V3-3 (teeth), V3-4 (one sentence in DESIGN-SYSTEM 7c), V3-5 (backlog) open.
- CI on 158f1101 was red in shard 4/6 for a stale test cache (the lead proved it: 2 shaded splits against 25); `as_2_8_1` now clears the tests' caches. The browser job's result on 158f1101 was not read.
- **R-A193-27 (V3-1).** Right cure: a restore marks every schedule list of a format-8 record as told, so the "may not say where work stopped" sentence never shows for it. It draws nothing wrong and the sentence says "may",
  so it does NOT reopen the build by itself: do it with the first fix that changes `src/` after test 1; if none does, disclose it in the README and the backlog.
- **Handed to A194 at this point** (this session's context at 85 %): the operator's test, Fable's round, the close-out, the merge. NEXT-LEAD-PROMPT.md is the order of work.
- 2026-12-24 01:38Z: the operator on test build 1: "all 10 Pass"; the version line's screenshot asked for. CI on 7cfa3234: green but for the installer lockstep test (red by design), browser and macOS green.
- The screenshot came: `LODESTAR 2.9.0 TEST1 2026-12-24 4782869` on the operator's own computer. The gate for test 1 is met, 10 of 10. A193 closes here.
