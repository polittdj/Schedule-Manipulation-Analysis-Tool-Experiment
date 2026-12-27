# ADR-0581 — LODESTAR 2.8.1: a White or Grey background per swimlane, "Pushed by / Why" on the Compare slide, and the marking always in view

**Status:** Accepted — the operator passed nine of ten lines on test 1 and all five on test 2 (2026-12-22) · **Date:** 2026-12-22 · **Session:** lead A192 (`…yysuePD9Cntng2jmJt`) · **Branch:**
`claude/wonderful-dijkstra-xfh7pf`, PR #767 (base `main` 932d0e8e) · **Ships:** LODESTAR **2.8.1** (`web/lodestar_shell.py` `VERSION`), package
**1.0.325** · **Closes:** ADR-0580 §8.7 (the marking switch out of view) · **Extends:** ADR-0580 (2.8.0), ADR-0578 (item 2), ADR-0564 (§2 records a
deviation) · **Operator:** David Politte

> **Evidence.** Paths are repository-relative. The running record is `docs/STATE/lodestar-2.4-build/wip/notes/session23/` (PLAN-A192.md,
> PLAN-ATTACK-A192.txt, LEAD-A192-LOG.md, B1-NOTES.md, B2-NOTES.md, FIX-NOTES.md, VERIFY-A192-fable.json and its rounds 2 to 4, test-build/).
> A figure is the agent's or probe's as printed; one the lead measured is marked **(lead)**.

## 1. Context

Three asks. On test 2 of 2.8.0 the operator asked for White and Grey for a swimlane and then said which: "I am not asking for a white bar … the option to have the
background of a swimlane be white." The same day they said yes to an option that shows on the exported slide what pushed a slipped task. And 2.8.0 disclosed that
its marking switch, a LAW 1 control, leaves a window narrower than about 1,200 px. The operator chose from pictures before anything was built: "Build with light grey"
(2026-12-22).

## 2. Deviation from ADR-0564

One verifier (Fable 5.2, effort high) with its own re-verifies, not the second verifier ADR-0564 sets for a stage that touches LAW 1: the operator named the verifier.

## 3. Decision

### A. Swimlane backgrounds
- Per swimlane, by its name (`colour_key`): its own tint (band 16 %, name block 28 %), **White** `FFFFFF` or **Grey** `E2E2E2`, over the WHOLE swimlane: band, name
  block and Compare's CHANGE SUMMARY box. Bars, the 3-pt edge and the legend chip keep the swimlane's colour.
- `E2E2E2` is a true neutral: a grey at the bands' 16 % is 7.8 RGB units from Steel's band. It keeps the muted ink at 4.5:1 and every bar but Gold at 3:1; Gold has its
  white outline, as today.
- On the page White paints nothing and Grey is an ALPHA token (`--lane-ground-grey`), so the month lines still show. In the dark views White is the slide's ground
  and Grey the most that keeps every bar at 3:1 (seen as `181E29`, `121212`, `101B1D`).
- The exports draw a hairline under a White swimlane that meets another White one, or the end: they had no divider.
- **Two panes, each named for what it colours** (R-A192-14). Test 1 had one pane with a colour list and a background list per swimlane; the operator: "Its repetitive", then "They are
  two different things." Now **Format ▸ Swimlane background colour…** (light tint of its bar colour, White, Grey) and **Format ▸ Bar and milestone colour…** (2.8.0's
  ten colours, until now "Swimlane colours…"), each one heading row and one list per swimlane, with its own reset, action, route and undo step.
- `Lane.ground`, named in `ADDED_2_8_1_LANES`, is written to the layout only where chosen. No pinned digest changed.

### B. "Pushed by / Why" on the slide
- A switch on Compare (Format), OFF by default. ON, each slipped line of the CHANGE SUMMARY ends `; pushed by UID 22, 23` or the reason, on the page, the PowerPoint and
  the PDF. "UID" is always said: "+21 cal d; pushed by 15" reads as days. Unique IDs only (LAW 1, G49).
- A box gives whole sentences when all fit at 4.5 pt or more with nothing left to the log, else short forms (`schedule_push.reason_short`, in the sentence's own words).
  Other changes may move into "+N more", whose N stays exact.
- Not traced (a list on a side, or schedules not held): the boxes are the OFF boxes and ONE note says why.
- Both Compare cache keys carry the switch and whether each side HOLDS its schedule: a document is equal with and without it, so a slide laid out while one was let go was
  served after both were loaded again (found by the plan's attacker, reproduced, tested).

### C. The marking always in view
- In a narrower window the command box gives way, then the tagline, then the header wraps: the marking switch, Undo, Redo and Quit are in view from 1,440 to 360 px.
- Both marking bars are PINNED to the studio's frame. No menu, pane, opened handling notice or message covers one, from 200 px high. In 2.8.0 the opened notice and a stack of
  messages could.

### D. Record format 7
- Written only when a background is on the exported page or the switch applies; else the record is format 6 or its base, as 2.8.0 wrote it. The hand-off said format 6: REFUTED, since
  released 2.8.0 drops an unknown key of a format-6 record without a word. It refuses 7 by name.
- One predicate (`is_extended`) and one function that decides the number last (`extend_record`), shared by the record and the deck's Title, which names 7 from now on.

## 4. QC-3 — premises attacked before the first edit

| # | Premise | Result |
|---|---|---|
| P1 | The options fit record format 6 | **FELL** → format 7 |
| P2 | Grey at the bands' 16 % | **FELL** → `E2E2E2` |
| P3 | Bars keep 3:1 on White and Grey | HELD for solid bars; finished parts and a Gold ghost disclosed (§7) |
| P4 | The exports separate two White swimlanes | **FELL** → a hairline |
| P5 | White is white in every view | **FELL** → the ground in dark views |
| P6 | Pushes fit the box | **FELL** in part → short forms, "+N more" |
| P7 | Shrinking the command box fixes the header | **FELL** (47 px out at 960) → three steps |
| P8 | A default field is stripped from every layout JSON | **FELL** → both writers strip it |
| P9 | The band is the only tinted surface | **FELL** → the summary box follows |
| P10 | The words before ":" are a true short reason | **FELL**: they drop a constraint's type → `reason_short` |
| P11 | The cache key knows whether schedules are held | **FELL** → §3 B |

## 5. Evidence that only the intended bytes moved

- **(lead)** 1,015 slides (the 761 deck cases, 254 of them again with chosen colours and, on the Timeline, a hand item), the program's name held equal: **5,075 of 5,075** PowerPoint, PDF, Excel,
  record and layout JSON identical to 932d0e8e. A planted name-block tint was seen in 27 of 27. Taken on 206dad03; the fixer repeated 790 of them after round 1, 0 differ. The
  sessions are POLARIS²'s, so its exports are covered.
- Builder 1: 80 files written by the released 2.8.0 restore here; it refuses 60 of 60 format-7 files by name.

## 6. Verification

- **Builders:** 51 and 43 mutants, all red by name.
- **Round 1 (Fable, 206dad03):** 71 mutants, 7 findings. F1, PRODUCT, LAW 1: the wrapped header pushed the FOOT marking bar out of a narrow and short window (360 px wide under 400 px high),
  where 2.8.0 showed it. F2, F3, TEETH, LAW 1: no test held the marking on an export that uses an option, or in a session that restores one. F4-F6 on constructed inputs. All fixed.
  Pushes: 1,990 slipped lines equal to Excel's cells; no predecessor's name on slide, PowerPoint or PDF.
- **Round 2 (Fable, c272d995):** the six fixes hold; 5 findings. N1, TEETH, LAW 1: the marking test exported one-slide decks only. N2, PRODUCT, LAW 1: messages over the top bar. N1-N4 fixed by the
  lead, 10 of 10 mutants red; N5 disclosed.
- **Round 3 (Fable, narrow, 24f2a695):** the product right everywhere measured (13,440 message checks, 9,024 notice sizes, 72 prints). N6, TEETH, LAW 1: the push deck never said "pushed by
  UID"; fixed (four slides, the words on each), red on its two mutants **(lead)**.
- **Round 4 (Fable, narrow, the two panes, 97664614):** no defect the change introduces: 480 layouts, 22,880 window sizes with a pane open, 3,000 fuzzed posts, 270 exports hash-equal. Three TEETH
  closed, each red on its mutant **(lead)**; V4-4 is §7.9.
- **CI found what this machine could not:** a control in the header test asked for 2.8.0's credit strip to be over 140 px; it is 143 here and 126.5 on CI, whose font for ⌘ and ⇧ wraps a line less. The
  product's own strip is 65 px on both. The control now asks for more than 100.

## 7. DISCLOSED LIMITS

1. 2.8.0 drops a background and the switch silently from a 2.8.1 PowerPoint that lost its hidden record.
2. A restored Compare needs both schedules again: the record carries the switch, never the traced text.
3. On a busy Compare more changes go to "+N more" (Hard_File updated to updated2: 16 to 32 over its swimlanes), in type as small as 3.2 pt, which is today's floor.
4. On Grey the finished part of Gold, Orange and Teal bars and a Gold PRIOR ghost are paler than on their own tint. White improves all of them.
5. Grey is faint in the dark views (1.07-1.10:1 from the ground).
6. Under about 330 px high the opened handling notice is a sliver, and at 200-220 px high a focus scroll can leave the switch under the top bar (Enter still works).
7. The command palette, the full-screen slide and the tour dim the whole frame, the bars included, as in 2.8.0.
8. The page's summary box is 12 % of the hue and the exports' 10 %, as before.
9. With scripting OFF a refused choice's sentence lies under the pane it lands on, as in 2.8.0. The page's own lists offer valid choices only.
10. The Excel export's settings sheet still says `swimlane colour 1`, and the legend note "swimlane colour chips": export bytes do not move for a word.

## 8. UNVERIFIED

Real PowerPoint, Edge and Windows beyond the operator's test; Firefox and Safari; how a projector shows `E2E2E2`; the operator's MS Project Task Path check of ADR-0578's item 2.

## 9. Operator's test

- **Test 1:** `LODESTAR-2.8.1-test1.zip` (sha256 `9bb8856c…`; pyz `688e7b48…`), the tree of `24f2a695`. A first "PASS on all 10" was withdrawn by the lead: the operator's next message showed the
  zip was not on their computer, so the build had never started. Run again: **nine PASS**; line 2 asked for the plainer panes.
- **Test 2:** `LODESTAR-2.8.1-test2.zip` (sha256 `23a3a8a5…`; pyz `013349a9…`), the tree of `f18470c7`: the two panes. **PASS, 5 of 5 lines** (2026-12-22).
- The merged tree's `src/` differs from test 2's by the version line alone; the rest is tests, documents, and the rebuilt archive, wheel and installers.

## 10. Consequences

- README ("What changed in 2.8.1", limits), USER-GUIDE, DESIGN-SYSTEM §7c. Wheel and nine installers rebuilt last.
- **Next (PART-G-ONEPAGER-REQUESTS.md, the operator's six requests of 2026-12-22; order delegated to the lead):** 2.9.0 waterfall order, swimlane lines, task splits; 2.10.0 the
  three-tier timescale; 2.11.0 moving tasks by hand; then the Marco rename, then the .exe.
- **Backlog:** as ADR-0580's; the finished-part tones on pale grounds; §7.9.
