# ADR-0582 — LODESTAR 2.9.0: swimlanes in waterfall order, a line between swimlanes, and MS Project's task splits drawn

**Status:** Accepted — the operator passed ten of ten lines on test 1 (2026-12-24) · **Date:** 2026-12-24 · **Session:** leads A193 (`…yus3wj8LJoPn4MA6S1`, the build) and A194
(`…yxS9aUHt6JmhtXrLRf`, the close-out) · **Branch:** `claude/tender-fermi-5b8l4g`, PR #768 (base `main` efa90cea) · **Ships:** LODESTAR **2.9.0** (`web/lodestar_shell.py`
`VERSION`), package **1.0.326** · **Extends:** ADR-0581 (2.8.1; its White hairline becomes a case of the line), ADR-0564 (§2 records deviations) · **Operator:** David Politte

> **Evidence.** Paths are repository-relative. The running record is `docs/STATE/lodestar-2.4-build/wip/notes/session24/` (PLAN-A193.md, PLAN-ATTACK-A193.json, LEAD-A193-LOG.md, B1-, B2-, B3-
> and FIX-NOTES.md, VERIFY-A193-opus1 to 3.json, pictures/, test-build/). A figure is the agent's or probe's as printed; one a lead measured is marked **(lead)**. R-n is ruling R-A193-n.

## 1. Context

Three of the operator's six requests of 2026-12-22 (PART-G-ONEPAGER-REQUESTS.md), verbatim:
- "In each swimlane I want the tasks/milestones ordered by the task/milestone with the earliest finish to the task/milestone with the latest finish so it looks like a "waterfall""
- "I want each swimlane to have a light dark boarder or a light dark line separating them from one another. You choose."
- "I also want to see taks-splits when a task in the MS Project test file has a split associated with it."

Pictures came before any code. Asked (1) one task per row, (2) the grey line, (3) dotted splits, (4) may a flagged summary bar sit below its own tasks, the operator answered (2026-12-23): "1. yes...but
for long lists I don't care if you put two per row. 2. yes 3. yes 4. no".

## 2. Deviations from ADR-0564

- **Verifiers.** Fable's week stood at 92 % until 2026-12-24 05:01Z. So two blind Opus rounds judged the build, a third re-verified the fixes, and Fable was the LAST verifier, after the operator's
  test and before the merge: two agents, one brief, separate scopes. The operator approved that order with the plan.
- **TEETH findings** V1-2 to V1-6, V2-4 to V2-6 and the last verifier's five were fixed at once (R-26), not held for a backlog.

## 3. Decision

### A. Waterfall order (`reports/onepager.py` `waterfall`, `take_row`, `paginate`)
- In a swimlane: by finish, then start, then row. Milestones and risks stand at their date; Compare uses the finish its label states (REMOVED: the prior one). The swimlanes' own order, the Excel tables and
  the DATA drawer do not change (R-1, R-3).
- One item per row. TWO may share a row only when one per row needs more than one slide, or type under 7 pt, and only for a gain: fewer slides, or as many at a larger type where the type was under 7 pt. One
  choice for the whole deck (`Deck.per_row`). An item goes to the first row, at or after the last shared one, that holds one item ending 4 pt before it: a waterfall, and a second to its right (**R-21,
  replaces R-2's "strictly one per row"**).
- A flagged summary stands directly above the first of its OWN selected tasks in that swimlane, the outer above the inner, and no own task is beside or above it. `OnePagerItem.parent` (from the file's outline, looked
  through unselected levels) says whose it is (**R-22**, the operator's answer 4).

### B. The line (`lane_dividers`, one rule for five painters)
- 0.6 pt, `5B6675`, in the middle of the gap between every two swimlanes, across the name column and Compare's CHANGE SUMMARY; under the last only when it is White, 0.5 pt below it (R-4). At least 3.6:1 on every ground; 2.8.1's
  `C9D1DC` was 1.5:1 on white. It is in the four views, print, PowerPoint, PDF, and POLARIS²'s two One-Pager pages. `--lane-divider` is the exports' colour in Bright and print, `--text-muted` in the dark views (**R-16, corrects the plan**).

### C. Splits (`reports/onepager_splits.py`, new)
- `OnePagerItem.pieces`: dates, from the reader's `SchedTask.segments` (R-5). No pieces: one bar, as before. Pieces are joined by a dotted grey line; the task's own start and finish never move; a stop too short for the day grid
  is one day wide (R-6). A stop of under one working day is still no split (R-10).
- A piece under **3 pt** is widened toward 3, the floor every bar has, as far as the WIDER gap beside it has room: that gap keeps the larger of 1 pt and half its true width (one under 1 pt gives nothing), so none
  closes (**R-17, replaces the plan's 1.5 pt**).
- The finished part is shaded on the pieces only, up to the file's Stop (R-7), and a piece that was over by the Stop is shaded whole. The mark stands only inside a piece.
- A text stands whole on a piece, beside the bar, or in a stop with the dots broken around it, never across an edge (R-18); on Compare, in the part of a stop clear of the prior outline (R-19). A window that opens on the day work resumed
  gives the bar ONE label with both dates: the start date is not that piece's.
- An edge between a piece and a stop stands at the START of its date, as every bar's end does: the last day worked lies under the dots (§7.10).
- Compare draws the prior outline in its own pieces, without dots. It still compares dates: a stop that changed while the dates did not reads "unchanged" (R-11).
- The layout hands painters finished lists; none computes a date (R-8). PowerPoint keeps ONE `Activity:` shape per task. The legend's "Dotted: work stopped" stands only on a slide that shows a stop; the hover gives each piece's dates (R-9).

### D. Record format 8, `parents`, `unread` (`reports/session_payload.py`)

| Key of a list | Written | Format | Released 2.8.1 (run on its archive, sha256 `1f469392…`) |
|---|---|---|---|
| `pieces` | when any selected task has a split: any schedule, either side of Compare, outside the window too | **8** (R-12) | refuses by name: "the record is format 8; this program reads formats 1, 2, 4, 5, 6 and 7" |
| `parents` | when a selected task stands under a selected summary | unchanged (**R-23**) | opens the file, drops the key, draws its own order: nothing false |
| `unread` | when a selected task's work records could not be read: Unique IDs, never the reason | unchanged (**R-24**) | opens the file, drops the key: it names no such bar |

- With none of the three the record is byte for byte 2.8.1's. At most 5,000 pieces, at export and at restore; a bad record is refused by name. The Excel export carries each key in a sheet of its own and a count, so a deleted line is refused.
- LAW 1 (R-14): what newly travels is the dates of a selected split task's pieces, its done part, and Unique IDs already in the rows. No name that was not in the export already (a dotted line's shape is named after its task), no unselected task.

### E. What the page says
- A bar whose work records could not be read is solid, unshaded and named, at 0 % too, and after a restore (R-24). On Compare a PRIOR outline that could not be read is named as well.
- A restored schedule list with no pieces says once that the file may not say where work stopped (R-13); on Compare a restored PRIOR with no pieces says so of the prior dates (**R-25**). Never of an Excel list.

### F. Other rulings
R-15 the label stays 0.60 of its row: at 0.66 the tails of y, p, q, g and j are cut inside a bar (replaces R-3's "may grow"). R-20 the mock-up is a sketch, not the build. R-26 V1-2 to V1-6 fixed at once, each red on its mutant. R-27: §9.

## 4. QC-3 — premises attacked, before the first edit and after

| # | Premise | Result |
|---|---|---|
| P1 | Finish order, ties by earlier start | HELD |
| P2 | Sharing rows saves slides | **FELL** in the plan ("no slide on any real file"), and that **FELL** too: the lead had tried one pattern. R-21's: 75 tasks 1 slide (strict 2), 185 tasks 3 (4) **(lead)** |
| P3 | Format 8 only when a split is ON the slide | **FELL** → whenever a selected task has one |
| P4 | 2.9.0 opens its own PowerPoint after the hidden record is stripped | **FELL** (refused all three) → rebuilt, and it says the stops are lost |
| P5 | A damaged Excel export is refused | **FELL** → counts, and a "Piece" column |
| P6 | The prior outline can stay one shape | **FELL**: it reads as a NEW stop → its own pieces |
| P7 | "Never close a gap" is enough for tiny pieces | **FELL** → a floor, later 3 pt (R-17) |
| P8 | Names in a piece, dates at the bar's ends | **FELL** under a date window → a piece or a stop |
| P9 | The done mark goes where the work stopped | **FELL** (4 real tasks: in a gap) → only inside a piece |
| P10 | The line fits under a White last swimlane | **FELL**: it cut the "Data date" caption → half a point higher |
| P11 | POLARIS²'s page needs no line | **FELL** → the same line |
| P12 | Draw first, format after | **FELL** → format first |
| P13 | One byte check at the end | **FELL** → after every stage |
| P14 | The page's line can take `--text-muted` | **FELL**: `#536276` in Bright → a token of its own (R-16) |
| P15 | `parents` needs format 8 | **FELL**: 2.8.1 opened 12 of 12 → no number (R-23) |
| P16 | A done part of 0 whole days shades nothing | **FELL** on a real task (UID 4593): its finished one-day piece looked not started → shaded |

## 5. Evidence that only the intended bytes moved

`tests/conftest.py` `put_back_2_8_1` puts back 2.8.1's order, packing, line, undrawn splits and record. Under it, **(lead)** 1,015 cases (the 761 deck cases, 254 of them again with chosen colours and
backgrounds): **5,075 of 5,075** PowerPoint, PDF, Excel, record and layout JSON identical to efa90cea, after each stage and on the final source; taken again on the head 85b32b5e for this ADR. Planted faults (a tint, the line's colour, pieces or done parts left in) were
seen. **(lead)** Order, from the raw XML alone: 18, 46, 39, 75 and 185 tasks, 0 out of place.

## 6. Verification

- **Builders:** 39 mutants (record), 46 (split layout) and 35 (painters), all red by name but one, equivalent; the order's and the line's all red. Fix rounds: 35 and 30, again one equivalent alive. Split bars are judged against MPXJ's table and MS Project's screen, never our own output.
- **Opus 1, blind (order, line, record, 20fc3812):** 102 mutants, 7 findings. V1-1, PRODUCT, LAW 2: a restored bar whose work could not be read lost its warning → R-24. V1-7 → R-25. V1-2 to V1-6, teeth and notes, fixed.
- **Opus 2, blind (the drawn splits, 158f1101):** 96 mutants, 8 findings; about 24,000 split bars and 680 split outlines read out of the PowerPoint match the raw XML and MPXJ. V2-1 to V2-3, PRODUCT: an unread PRIOR outline unsaid; UID 4593
  (P16); a start date heading a resumed piece. All fixed, with V2-4 to V2-6 and V2-8.
- **Opus 3 (re-verify of the fixes, a85ffd9c):** no PRODUCT finding; 40 mutants. V3-2 and V3-3 (teeth) and V3-4 (one sentence of DESIGN-SYSTEM §7c) went in with the close-out; V3-1 and V3-5: §9.
- **Fable, the last verifier (two agents, sent to what the others had not checked, 85b32b5e; `session25/VERIFY-A194-fable.json`): no defect in the program, none of LAW 1.** 73 mutants, 64 red by name.
  - A (LAW 1, the record, Python 3.10, native .mpp, session state, time): 398 hostile uploads of 199 broken records and 159 damaged workbooks through the real doors, no crash and no hang; 14 decks marked on every slide, page and
    sheet; the 19 .mpp files of the intake that have no committed XML, through the program's own door; 6,600 random steps of undo, swap, mapping and restore with nothing stale; 3.10 answers as 3.13 in 1,045 facts.
  - B (every drawn date against its own reading of the raw XML, the four views and print, POLARIS²'s two pages, the README's words): 0 wrong on the Timelines of seven files, two schedules sharing 104 Unique IDs, Compare, Swap and 11 windows.
  - **Two guards had holes, both held the merge (A-1, A-2):** no test asked the marking of the three sheets new in 2.9, nor that a stop is DRAWN on a Timeline of several schedules. The program was right on both. Closed with A-3, B-4
    and B-5: eight tests, tests only. A re-verifier who had not written them planted 50 mutants on them and on V3-2 and V3-3: every mutant behind
    those findings is red by name, and 47 of the 50. Of the three that lived one is equivalent, one was too weak (red once corrected), and one was a sheet whose first page prints no header; the marking helper refuses
    that now, red on the mutant **(lead)**. The README's wrong words (B-1, B-2) are corrected; B-3 and A-4 are limits now.
- **CI found what one machine did not:** the helper of §5 left 2.8.1's slides in the tests' own caches, so a shard went red. It clears them now, at both ends.

## 7. DISCLOSED LIMITS

1. The waterfall takes more room. On 60 made-up lists 2.9.0 takes 95 slides against 75; 19 take more, none fewer. On real lists: 185 tasks 3 slides (2.8.1: 2), 46 tasks 5.7 pt (6.0) **(lead)**. More links then end on another slide; they are named, not drawn.
2. 2.8.1 cannot open a slide with a split task selected. An older export opens here in the new order, and cannot show stops.
3. A deck that lost its hidden record loses pieces, `parents` and `unread`: solid bars (the page says so), a summary ordered like any task, no bar named.
4. On a crowded slide a short stop is a notch, and a widened piece looks longer than its days.
5. A 2.9 export where one schedule has a stop and another has none (either side of Compare, or a Timeline of several) says after a restore that the file "may not say where work stopped". It does say it. Nothing is drawn wrong (V3-1).
6. Compare with a date window can name a task as "this bar" when only its PRIOR outline is in the window (V3-5).
7. A window that opens a day or more after work resumed cuts that piece and keeps the plain bar's dates: the task's start date stands at its head.
8. A date edited by hand in the pieces sheet, still in order and inside the row, is taken.
9. A very long list takes about twice as long: 1,415 tasks 10.9 s to draw the first time (2.8.1: 6.8), 2,829 22.4 s (11.8); in an earlier run on another machine 300 took 1.75 s (0.75). Both packings are laid out. Linear, no cliff found.
10. A stop is drawn from the start of the last day worked: under a short window that day lies under the dots and a one-day stop looks two days wide. The hover and the Excel export give the true dates.
11. In the three dark views a finished piece is faint against its swimlane (1.7:1 measured in Dark); the tones are 2.8.1's, but those bars had no shading then.

## 8. UNVERIFIED

What MS Project itself draws for work that pauses only over nights and weekends (UIDs 621, 732, 5259, 5766, 5767, 7376, 7378), and for a task whose Stop lies inside a stop (File2's 4136); elapsed-duration tasks with stops (no file has one); real PowerPoint, Edge and Windows beyond the operator's test; Firefox and Safari.

## 9. Operator's test and backlog

- **Test 1:** `LODESTAR-2.9.0-test1.zip` (sha256 `3ba00c97…`; pyz `e57bd2d0…`), the tree of 47828691 with its version line changed. **PASS, 10 of 10**: "all 10 Pass" (2026-12-24), and the version line seen in a screenshot from the operator's computer.
- The merged `src/` differs from test 1's by the version line alone; the rest is tests, documents, and the rebuilt archive, wheel and installers. So no second test was asked.
- **Backlog:**
  - **V3-1, R-27:** a restore marks every schedule list of a format-8 record as told, so §7.5's sentence stops. It goes with the next change to `src/`; it does not reopen this build.
  - **V3-5:** ask the bar's own place, as the prior notice asks the outline's.
  - **V2-7:** five small tests: a name centred in a stop; the dots take no pointer; the page's corner arcs; the count when bars of two reasons are named; "And N more" on the 0 % notice.
  - The drawing time of a very long list (§7.9) and the finished tone in the dark views (§7.11).
  - As ADR-0581's.

## 10. Consequences

- README ("What changed in 2.9.0", limits), USER-GUIDE, DESIGN-SYSTEM §7c. Wheel and nine installers rebuilt last.
- **Next:** 2.10.0 the three-tier timescale; 2.11.0 moving tasks by hand; then the Marco rename, then the .exe.
