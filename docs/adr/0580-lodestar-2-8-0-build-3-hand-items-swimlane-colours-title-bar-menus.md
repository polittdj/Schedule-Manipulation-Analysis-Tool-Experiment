# ADR-0580 — LODESTAR 2.8.0, build 3 of 3: tasks and milestones added by hand, swimlane colours you choose, and a title bar with menus

**Status:** Accepted — the operator reported **PASS on all three test builds** (test 1, 2026-12-20; test 2, 2026-12-21, 11 of
11 lines; test 3, 2026-12-21, 7 of 7 lines) · **Date:** 2026-12-21 · **Sessions:** lead A190 (plan, build, verifier round 1, both tests; session
`…yuQTY3ViJJPAoxBH7u`) and lead A191 (the Fable re-verify, close-out; session `…yv92NhcsBd48s3baW7`) · **Branch:**
`claude/peaceful-pascal-8282le`, PR #766 (base `main` 290c518) · **Ships:** LODESTAR **2.8.0** (`web/lodestar_shell.py`
`VERSION = "2.8.0"`), package **1.0.324** · **Amends:** ADR-0578 §12 (finish variance) · **Extends:** ADR-0578 (2.7.0),
ADR-0577 (2.6.0), ADR-0564 (§2 records the deviations) · **Operator:** David Politte

> **Evidence.** Paths are repository-relative. The running record is `docs/STATE/lodestar-2.4-build/wip/notes/session22/`
> (PLAN-A190.md, B-A-NOTES.md, B-B-NOTES.md, VERIFY-A190-round1.json, VERIFY-A191-fable.json, LEAD-A191-LOG.md, test-build/).
> Each figure is the agent's or probe's as printed; figures the lead re-ran are marked **(lead re-ran)**. Everything else is
> testimony carried with its source (QC-2). Probes and mutant batteries lived in the leads' scratchpads and are not committed.

## 1. Context

The third build of the operator's request of 2026-12-18 (`…/session20/NEXT-BUILD-REQUEST.md`): **item 8** (add tasks or
milestones by hand, in an existing or a new swimlane; their answer 3 adds an option to show or hide the "manually added" mark on
the export), **item 11** (change swimlane colours) and **item 12** (a title bar with drop-down menus; only required fields on the
page). On 2026-12-20 the operator settled that the screen matches the export and that a swimlane picks from ten named colours.

## 2. The recorded deviations from ADR-0564

1. **Verifier round 1 ran on Opus, not the strongest model.** Fable was at 100 % of its week (operator, 2026-12-20). The
   lead's reason: this build adds no number the engine computes, and its LAW 1 items are covered by mutants.
2. **The re-verifier of round 1's fixes was stopped at 94 % weekly usage** (R-A190-3) and the lead re-ran three mutants in its place.
   **CLOSED before this close-out:** after the weekly reset one Fable 5.2 re-verifier (effort high) ran on the frozen tree the
   operator passed (§10). R-A190-3 no longer stands as a deviation.

## 3. Decision, item by item

### Item 8 — hand-added tasks and milestones (Timeline only)

- **Stored apart, merged at draw time.** `st.onepager_manual` holds them; `onepager_common.timeline_doc(st)` is the derived list
  plus the hand items, and every reader that draws, tabulates, links or exports reads it. Whatever derives the list again
  (re-map, add or remove a schedule, a new target) never sees them, so it cannot drop them.
- **Identity.** Key `m{n}`, no Unique ID, Schedule column "Added by hand", never paired with a schedule task. At most 50; the
  51st is refused by name. A new swimlane exists through its first item and is drawn last.
- **Lifetime.** They outlive every action but **Clear** and a list that REPLACES a list. Undo and redo cover them.
- **The mark.** A dashed outline, one legend entry and "(N added by hand)" in the source line. **Format** switches it: off, the
  slide, PowerPoint and PDF say nothing of it (R-A190-2, V5). The record, the DATA drawer and the Excel export ALWAYS mark them, and
  a hand shape's alt text is `kind: manual` whatever the switch says, so no restore turns one into schedule data.

### Item 11 — swimlane colours

- **Screen = export.** The preview painted six hues of its own; it now paints the exporters' ten (`LANE_PALETTE`) through
  `--lane-N` tokens. Bright and print use the exact hues; Dark, High contrast and Console a computed lighter shade of
  the same colour (at least 3:1 on the view's ground, at least 4.5:1 inside ink), recomputed by `test_lodestar_lane_tokens.py`.
- **A choice** is keyed by the swimlane's name (`colour_key`), not its place, applies on both pages, and rides in the existing
  colour field of the layout: no layout field was added.

### Item 12 — the title bar and menus

- File · Edit · View · Format · Data · Help, each a `<details>` holding real forms or links; an entry that needs input opens a
  pane (`:target`, a dialog when scripting is on). The side panel holds only what is still REQUIRED and goes when nothing is.
- **Never in a menu:** the marking switch (LAW 1), the data date, Undo and Redo. Every id of the old page survives once.
- DESIGN-SYSTEM §7c is amended for the frame.

### The band across the chart (the operator's report on test 2, 2026-12-21)

> "The swimlane colors don't carry accross the page the way they should into the Gantt Chart."

- **Diagnosis (lead A191, by pixels, 2.7.0 against test 2).** Not a gap: the band ran the full width at 7 % of the hue in both. In Dark, High
  contrast and Console item 11's darker hues had made it FAINTER than 2.7.0's (example list, Dark, lane 1: (17,26,40) on a (14,21,32)
  ground, where 2.7.0 had (21,30,47)); no builder or verifier had measured a tint made from a changed hue.
- **The operator chose** to fix it before the merge ("Fix the bands first") and approved the picture ("Build these bands").
- **Decision.** The band is **16 %** of the hue and the name block **28 %** (were 7 % and 16 %), one pair (`BAND_TINT`, `NAME_TINT` in
  `reports/pptx.py`) for the page, the PowerPoint and the PDF.
- **What a stronger band costs, and the answer.** A bar must still be seen on it. The dark views' shades were recomputed by their own rule against
  the 16 % band (Blue, Purple and Rose in all three, Olive in Dark and Console). Bright and print keep the exports' exact hues; Gold
  alone is under 3:1 on its own band there (2.76), so the page outlines every bar and milestone in the slide's ground, as the exports
  always have in white (Gold against the outline: 3.25:1).

### Record format 6

Written ONLY when a hand item or a chosen colour exists: the base record (1, 2, 4 or 5) plus `base`, `colours`, `manual` and
`manual_mark`. `base_format()` is the one accessor for every rule on lists. LODESTAR 2.7.0 refuses it by name on all three
carriers (run on the released archive). A default session's record and Excel export are what 2.7.0 writes, byte for byte; its
PowerPoint and PDF differ in the swimlanes' two tints and nothing else (§6).

## 4. Rulings

- **Operator:** finish variance is out of build 3; the ten named colours and screen = export (2026-12-20); test 1 PASS
  (2026-12-20); test 2 PASS, 11 of 11, "Fix the bands first" and "Build these bands" (2026-12-21); test 3 PASS, 7 of 7 (2026-12-21).
- **R-A190-1:** "1 items" stays. The source line's words are frozen by R-42; the plural fix would move export bytes on one-item
  lists here and in POLARIS².
- **R-A190-2:** under the stopping rule written before the round, V1, V2, V4 and V5 reopened the stage; V3, V6 and V7 (constructed
  inputs) and V8 (text) were fixed in the same round. Mark off drops the source-line count. A hand item's name or new-swimlane
  name with a character XML 1.0 cannot carry is refused. A re-bind never targets a hand item, nor moves a hand key by identity.
- **R-A190-3:** the stopped re-verifier (§2, closed).
- **R-A191-A** (on the Fable re-verify, §10): test build 3 was needed anyway, so everything cheap was fixed before it. R-A191-6 (a Timeline of
  hand items alone names them as its source with the mark off) is kept and disclosed.
- **R-A191-B** (on the re-verify of the band change, §10): the page's name block follows the exports' 28 %, which is what the operator was
  told; the picture they approved had shown it at 39.5 %, and the test-3 hand-over said so. A prior ghost under its current bar is accepted.

## 5. QC-3 — premises attacked before the first edit (PLAN-A190.md)

| # | Premise | Result |
|---|---|---|
| P1 | The layout re-flows once a hand item joins | SURVIVED |
| P2 | Hand items can live inside `st.onepager` | **FELL** — a re-map drops them → held apart |
| P3 | New record keys need no new format | **FELL** — 2.7 silently accepts unknown keys → format 6 |
| P4 | A hand item without a Unique ID is safe on Compare | **FELL** — a false "slipped +30" → Timeline only |
| P5 | One colour per swimlane already exists | **FELL** — screen 6 hues, export 10 → screen = export first |
| P6 | The export hues work in every view | **FELL** for the dark views (2.81–2.87:1) → computed shades |
| P7 | A colour keyed by place survives a re-map | **FELL** → keyed by name |
| P8 | `<details>` menus and `:target` panes work without scripting | SURVIVED |
| P9 | The header is refreshed by the script's region swap | **FELL** → the menu bar is a third region |
| P10 | The build is LODESTAR-only | **FELL** (partly) → §7 |
| P11 | The default state keeps today's export bytes | **VERIFIED** (builder A), scoped: a new layout field would move the studio-state pins, so none was added; the pins go red by name on a planted one |

## 6. Evidence that only the intended bytes moved

- **Before the band change, the integrator's classified diff against 2.7.0's tree (`290c518`):** 8,006 export pairs (PDF 2,328, PowerPoint 1,739, Excel
  1,181, record 2,758), **all identical** in a default session, 0 unclassified; 115 studio states and the DOM census classified,
  0 unclassified.
- **The classifier has teeth:** 32 of 32 plants refused by name. One first escaped its named reason; the classifier was fixed and
  the real classification re-run.
- **The band change (lead A191).** The exports of the 761-case deck population, rendered from the new tree with the two tints put back
  to 7 % and 16 %, against test 2's tree: **2,283 of 2,283 files identical**. So the two numbers are the only cause of every byte that moved.
  As built: the 761 Excel exports are identical; the 761 PowerPoint exports are identical once the fills of the "Lane:" and "Lane label:" shapes are
  blanked; the 761 PDFs differ.
- **No byte pin was re-pinned.** Tests that hold an export to an earlier tree's bytes render with 2.7's two tints (`tints_of_2_7`,
  `tests/conftest.py`) and keep their digests; the tints themselves are held without that fixture.
- **Test build 3** is `f70ee61` with only its version line changed (diffed member by member). The merged tree differs from it by
  this ADR, the documents, and the rebuilt archive, wheel and installers.

## 7. POLARIS² changes that ride this build

**POLARIS²'s One-Pager PowerPoint and PDF get the stronger band** (one writer serves both programs). Its page is not changed; it paints
hues of its own and always differed from its exports. No number moved. Before the band change its 761-case population was identical
to 2.7.0's (3,869 pairs). Shared code it now carries, inert there:
- `reports/session_payload.py` reads record format 6, and its sentences list "1, 2, 4, 5 and 6". POLARIS² wires no restore door
  and never writes format 6;
- `web/state.py`'s session and snapshot gain the colours, the hand items and the mark, never set by POLARIS²; its Timeline readers
  go through `timeline_doc`, which returns the same object when there is no hand item;
- `load_list` tells a format-6 export of a schedule for what it is;
- the exporters' `lane_colours` and `hand_mark` keywords, and `Placed.manual` / `dashed`, stripped from the layout at their defaults.

## 8. DISCLOSED LIMITS

1. **"1 items"** for a single item (R-A190-1).
2. **2.7.0 drops hand items silently** from a 2.8 PowerPoint whose hidden record was stripped. It is released and cannot change;
   2.8 restores them from the Title.
3. **Hand items: Timeline only, no edit.** No swimlane re-ordering.
4. **A control character in the slide Title** still makes a malformed PowerPoint, as in 2.7.0. Backlog.
5. **With scripting off a menu stays open** over the pane it opened until its name is clicked.
6. **Bright and print use the export's hues as they are.** Gold is the lightest, 3.25:1 on white; the other nine are 4.15 or more
   (**lead re-ran**; builder A's notes say 2.50, 3.18 and 3.32 for Gold, Teal and Orange, which is wrong).
7. **In a window narrower than about 1,200 px the marking switch is out of view** with scripting on, and the page does not scroll to it
   (measured in 20-px steps: 2.7.0 needs 1,240). The two marking bars stay in view, and the command palette (Ctrl+K) offers the same
   switch. Not made worse by this build; the fix is owed in 2.8.1, as it is the LAW 1 control.
8. **A Timeline of hand items alone says "Source: Added by hand" with the mark off** (R-A191-6): it has no other source to name.
9. **A stronger band makes the labels' halo more visible**: the page, the PowerPoint and the PDF all set each label on a halo in the slide's
   ground, and it shows more against a 16 % band than it did against 7 %.
10. **On Compare, a prior ghost lying wholly under its current bar is a hairline** on the page, as it has always been in the exports: the
    bar's new outline covers most of its dashes. The slip arrow and the CHANGE SUMMARY still say the move.
11. **Headless Chromium on Linux only** for the automated checks; the operator's tests were on Windows. Firefox, Safari not tried.

## 9. UNVERIFIED

- How PowerPoint itself draws the dashed preset: the XML is pinned, the rendered look is not.
- The operator's MS Project Task Path check for ADR-0578's item 2: still not received.
- The stronger bands and the outline in real PowerPoint and in Edge, beyond the operator's own test.

## 10. Verification

**Round 1 (Opus, frozen `93e8e6b4`): 8 findings.**

| | Kind | Finding | Fix |
|---|---|---|---|
| V1 | TEETH, LAW 1 | no test caught a hand shape losing its `manual` mark in the alt text with the mark off | mark-off twins of the alt-text and stripped-deck tests |
| V2 | TEETH | no test caught a several-schedules format-6 restore losing a schedule | both parts and the item count asserted, on each carrier |
| V3 | TEETH | the over-size refusal unpinned for format 6 | a format-6 twin |
| V4 | PRODUCT | scripting off: a refused first link, or the last link removed, landed on nothing, so the message was hidden | link actions land on an element that is always there |
| V5 | PRODUCT | mark off, yet the source line said "(1 added by hand)" | the count follows the mark |
| V6 | PRODUCT | a hand item's name with a control character broke the exports | refused by name |
| V7 | PRODUCT | a link to a vanished schedule task was re-bound onto a hand item | hand items are outside the re-bind |
| V8 | TEXT | a stale comment, an overstated docstring | reworded |

The fixes are `0b210d3c..6a2a02e3`, merged as `88a683f7` (the two trees are identical, **lead re-ran**). A190's own check on the
fixed tree: M1 1 red, M16 7, M15 2, control 284 of 284.

**The Fable 5.2 re-verify (effort high, frozen `88a683f7`, before this close-out).**
It re-ran each finding and tried more than 40 mutants (VERIFY-A191-fable.json). **All eight fixes hold.** No product defect on a tracked file but one
of wording; M1, M16 and M15 are red by name again; the default-session exports were byte for byte 2.7.0's (63 of 63 of its own pairs). Its
findings, all closed but the sixth:

| | Kind | Finding | Outcome |
|---|---|---|---|
| R-A191-1 | TEETH, LAW 1 | nothing tested the rule that lifts the marking bars above a tall open menu | a test in a 330-px window, with its twin |
| R-A191-2, -3 | TEETH | a stripped deck of several schedules with a colour or a hand item; the mark-off line of several schedules | two tests |
| R-A191-4 | TEXT | "added by hand, Added by hand" on the note of an item outside the window | fixed, red first |
| R-A191-5 | PRODUCT, constructed | the restore door took a hand item's name no export can carry; a lone surrogate left the page answering 500 | refused by name, red first |
| R-A191-6 | wording | a Timeline of hand items alone, mark off | kept, §8.8 |
| R-A191-7, -8 | TEETH, constructed | the record's cap for base 5; line feed and carriage return | tests |

**The re-verify of the band change (Opus, effort high, frozen `c3b613c`): 6 findings.** The page's name block was seen at 39.5 % where the exports
have 28 % (fixed, pixel test red first). The 2.7-tint fixture hid five of the six places that paint the tints (now read out of the files by
`tests/reports/test_onepager_band_tints.py`; the six go red one at a time). Three wrong or stale texts (fixed). The ghost (§8.10, accepted).

## 11. Operator's tests

- **Test 1:** `LODESTAR-2.8.0-test1.zip` (sha256 `0a23924f…`), the tree of `43e4b8a2`: items 8 and 11. **PASS** (2026-12-20).
- **Test 2:** `LODESTAR-2.8.0-test2.zip` (sha256 `325d7fcf…`; pyz `58add7cc…`), the tree of `88a683f7`: everything. **PASS on all 11
  lines** (2026-12-21); line 6 came with a new request (White and Grey for a swimlane), which they then clarified as BACKGROUND
  options, not bar colours, and with the band report (§3).
- **Test 3:** `LODESTAR-2.8.0-test3.zip` (sha256 `7d9568bb…`; pyz `33ab4fc6…`), the tree of `f70ee61`: the bands and the fixes of §10. **PASS, 7 of 7 lines (2026-12-21).**

## 12. Consequences

- `lodestar/README.md` gains "What changed in 2.8.0" and "Limits of 2.8". Package 1.0.324; the wheel and nine installers rebuilt last.
- **Finish variance** was mislabelled as a build-3 item by the README, HANDOFF and ADR-0578 §12. It is the operator's ruling 16 of
  2026-12-04, deferred by them on 2026-12-05 (`…/session7/S7-lead.md:133`), and never part of the 2026-12-18 request. It gets a
  numbers build of its own, against MS Project values.
- **Next, asked by the operator on 2026-12-21** (`…/session22/NEXT-LEAD-PROMPT.md`, Parts B, D, E and F): swimlane backgrounds (White, Grey); an option to show "Pushed by / Why" on the slide and exports; the rename to Marco with their robot logo; and
  one .exe that installs everything, after the rename.
- **Owed in 2.8.1:** the marking switch out of view in a narrow window (§8.7).
- **Backlog:** the Title's control characters; ADR-0578's engine one-block ruler.
