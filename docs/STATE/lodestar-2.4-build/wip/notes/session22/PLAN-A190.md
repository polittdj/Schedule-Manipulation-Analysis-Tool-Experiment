> Lead A190, approved by the operator 2026-12-20 (ExitPlanMode). Build branch: `claude/peaceful-pascal-8282le` (the session's assigned branch, in place of the `claude/lodestar-2-8-build3-<ts>` name the plan text uses).

# LODESTAR 2.8.0 — build 3 of 3 (the interface): items 8, 11, 12 · lead A190 plan

## Context
The operator's Word request of 2026-12-18 (`docs/STATE/lodestar-2.4-build/wip/notes/session20/NEXT-BUILD-REQUEST.md`)
was split into three builds (their answer 7). Builds 1 (2.6.0, ADR-0577) and 2 (2.7.0, ADR-0578 + ADR-0579) are merged:
`main` @ `290c518` (#765), package 1.0.323, highest ADR 0579. Build 3 is the interface:
- **Item 8:** add task(s) or milestone(s) by hand, pick the swimlane or make a new one, and the One-Pager re-flows. The
  operator's answer 3 adds an OPTION on the One-Pager export to show the "manually added" mark or hide it.
- **Item 11:** the user can change swimlane colours.
- **Item 12:** a Microsoft-style title bar with drop-down menus; only REQUIRED fields stay on the page.

**What the operator settled this session (2026-12-20):**
- Every older lead session is closed.
- Fable 5.2 is at 100 % until 2026-12-24 05:00Z. Overall weekly usage is 70–89 %.
- **Finish variance is OUT of build 3.** It is ruling 16 (2026-12-04), which the operator deferred on 2026-12-05, and it
  was never part of the 12-18 request. It gets its own numbers build after the reset, against MS Project values the
  operator supplies, with O3 and O5 answered first. `lodestar/README.md:491-494`, `HANDOFF.md:4,:65` and ADR-0578 §12 all
  mislabel it; the close-out corrects them.
- **Colours:** the screen matches the export, and each swimlane picks from 10 named colours.

Also out of scope: the ADR-0578 §8 backlog and the operator's MS Project Task Path check.

## QC-3 — premises attacked on the pristine tree (before any plan step was trusted)
Sources: four read-only mappers and a critic (workflow `wf_8342459a-c97`; reports in the scratchpad, `map_*.md`) and the
lead's own probes. Each premise was refuted or kept by evidence, not by reading alone.

| # | Premise | Evidence | Result |
|---|---|---|---|
| P1 | The layout re-flows once a hand item joins the document | Mapper probe: a 2030 milestone in a new lane gave lanes 3→4, `t1` 2026-07→2030-02, and old keys unchanged | **SURVIVED** |
| P2 | Hand items can just live inside `st.onepager` | Probe: `remap()` re-derives the document and **drops** the item. `merge(parts)`, `add_part` and a new upload do the same (`lodestar_schedule.py:315,667-717,786-865`) | **FELL.** Hand items live apart, in `st.onepager_manual`, and are merged after every derivation |
| P3 | New record keys are enough (no format bump) | Probe: the 2.7 reader **silently accepts** an unknown root key and an unknown key inside a list, so hand items and colours would vanish without a word | **FELL.** Record **format 6**, written only when hand items or colours exist. 2.7 refuses it by name (`check_format`) |
| P4 | A blank-UID hand item is safe on Compare | Probe: remove PRIOR's UID 14 from CURRENT, then hand-add the same lane and name +30 d. Compare paired them by name and reported a false "slipped +30" | **FELL.** Item 8 is **Timeline only**. Compare stays one PRIOR file against one CURRENT file, both from files |
| P5 | One colour per lane already exists, so a picker only overrides it | Screen `PAL=[3,1,2,5,4,6]` (6 hues) vs export `LANE_PALETTE` (10 hues): only lane 0 is the same family (`lodestar_slide.js:51,69-78`, `pptx.py:132-143`) | **FELL.** Item 11 first makes screen = export (operator's choice) |
| P6 | The 10 export hues can be used as-is in every view | Lead's contrast computation: against the dark ground (`#070B11`) 2E5C9A 2.87, 7B3F9E 2.81 and A0334F 2.84 (below 3:1 for non-text, WCAG 1.4.11); console ~2.95–3.02; inside ink ≥4.78 everywhere | **FELL for dark views.** Bright and print use the **exact** export hues. Dark, contrast and console use a lighter shade of the **same** 10 colours, computed to reach ≥3:1 on the view's ground and ≥4.5:1 inside ink, pinned per hue and view |
| P7 | A colour keyed by lane position survives a re-map | `Lane.color = index % LANE_COLORS` (`onepager.py:1636,4481`) is first-seen order | **FELL.** A chosen colour is keyed by `_lane_key(name)` (`onepager.py:1873`). Lanes with no choice keep the positional default, so a session with no choices draws today's colours |
| P8 | Menus can be `<details>` and still work with scripting off, including a 303 that lands on a fragment inside a closed menu | Lead's Chromium probe: a `#fragment` inside a closed `<details>` **opens it**; a `:target` pane shows (`block`) and is hidden without the fragment (`none`) | **SURVIVED** |
| P9 | The header is refreshed by the script's region swap | `studio_state(...)["regions"]` holds only `main` and `rail` (`lodestar_studio.py:3340-3344`); JS patches only tabs, undo/redo and the marking label (`lodestar_studio.js:238-265`) | **FELL.** The menu bar becomes a third swapped region, `bar` |
| P10 | Build 3 is LODESTAR-only | `web/onepager.py`, `web/onepager_actions.py` and `web/onepager_common.py` (Polaris²) import `session_payload`, `build_layout` and `LANE_PALETTE` | **FELL (partly).** ADR-0580 gets a "POLARIS² behaviour changes" section, and `tests/web/test_onepager_*` run at each join |
| P11 | The default state (no hand items, no colour choice) keeps today's export bytes | Not yet run. Plan: run the digest pins on pristine, then add a default-valued field in a scratch copy and see them go red by name | **UNVERIFIED.** First task of builder A, before any edit |

## Decisions (defaults — approving this plan approves them; tell me any you want changed)
**Item 8: hand-added tasks and milestones (Timeline only)**
- **Menu:** Edit ▸ *Add task or milestone…* opens a pane with these fields:
  - Name (≤120 characters);
  - Kind: Task or Milestone;
  - Start and Finish (a milestone has one date);
  - Swimlane: a list of existing lanes plus *New swimlane…* (a text box).
- **Removing:** each hand item can be removed. There is no edit; remove it and add it again.
- **Cap:** at most 50 hand items. The 51st is refused by name.
- **A new swimlane exists through its first item**, because an empty lane draws nothing. It lands **last**, after the
  file's lanes, in the order created. Lane re-ordering is NOT in this build (disclosed).
- **Identity:** a namespace of its own, key `m{n}`, with no Unique ID. The tables' UID cell stays empty, and the Schedule
  column reads "Added by hand". A hand item is never paired with a schedule task.
- **Survival:** hand items outlive re-map, add or remove a schedule, a target change and a new upload. They are cleared by
  *Clear*, or by loading a different list into the Timeline's list slot. Undo and redo cover them, because they join
  `lodestar_history.CONTENT`, `OnePagerSnapshot` and the layout-cache key.
- **The mark:** a hand item is drawn with a **dashed outline**, plus one legend entry, "Added by hand (dashed outline)".
  - Option: Format ▸ *Show "added by hand" mark* is **on by default**. Off draws hand items like any other item.
  - The option governs the slide, the PDF and PowerPoint only. The record ALWAYS marks hand items, so a restore never turns
    them into schedule data. The DATA drawer and the Excel export always say "Added by hand".
- **Links:** hand items can be linked like any other item.

**Item 11: swimlane colours**
- **Screen matches export.** There are 10 named colours: Blue, Orange, Green, Purple, Gold, Teal, Rose, Olive, Steel and
  Brown.
  - Bright and print use the exact `LANE_PALETTE` hues.
  - Dark, contrast and console use the computed lighter shades (P6).
  - Each colour has a token per view: `--lane-N`, `-contrast` and `-done`. No hex at a call site; the DESIGN-SYSTEM §0 /
    §7c rule holds.
- **Visible change for everyone:** on screen, lane 2 turns from teal to orange (and so on) to match the PowerPoint.
  The exports do not change.
- **Choosing:** Format ▸ *Swimlane colours…* shows one row per lane, each with a list of the 10 named colours, plus
  *Default colours* to reset them all.
- **Storage:** choices are keyed by lane name, held in the session, carried in the record (format 6), and covered by
  undo. On Compare they apply to both sides' lanes by name.

**Item 12: the title bar and menus**
- **Always visible:**
  - the page links (Timeline · Compare);
  - the **marking switch** (LAW 1 compliance chrome; DESIGN-SYSTEM §7c requires it in the frame);
  - the **Data date** (every slide states it);
  - Undo and Redo;
  - the slide and its pager.
- **Required, shown on the page only while needed:**
  - Choose a file (Timeline) or the PRIOR and CURRENT files (Compare);
  - for a schedule, the swimlane field and the include flag.

  Once these are satisfied, the side panel collapses and the slide takes the full width.
- **Menus**, each a `<details>` with real forms inside (no nested forms; with scripting off, 303 lands on a fixed fragment
  that opens its menu or pane):

  | Menu | What it holds |
  |---|---|
  | **File** | Open list or schedule; Add another schedule; Load example; Restore a slide; Clear; Export PowerPoint / Excel / PDF; Print; Quit |
  | **Edit** | Undo; Redo; Add task or milestone; Remove hand items; Logic links…; Remove all links |
  | **View** | the four views; Full screen; DATA table; Change history |
  | **Format** | Title…; Date window…; Swimlane colours…; Show "added by hand" mark |
  | **Data** | Excel columns (added fields); Risks; on Compare, Swap and Driving slack… |
  | **Help** | Tour; Show me; Keyboard shortcuts; Handling & export control |

- **Panes:** the controls that need input open a pane under the title bar, which is a `:target` section. The script turns
  each into a dialog, and Esc closes it. Every existing id (`lsFile`, `lsPptx`, `lsTitle`, …) survives, so the command
  palette and the tour keep working. The tour is re-pointed at the menus.
- **No new static JS file** (it extends `lodestar_studio.js` / `.css`), so the pyz member list (61) does not move.
- **DESIGN-SYSTEM §7c** is amended for the new frame. `docs/USER-GUIDE.md` and `lodestar/README.md` are re-described.

## Process (ADR-0564 with recorded deviations; usage 70–89 % → one agent at a time)
0. **Branch** `claude/lodestar-2-8-build3-<ts>` from `origin/main` (depth ≥ 6; fetch first). Open ONE draft PR (merge
   commits only). Before any integration, read the remote head of the branch (two-leads trap).
1. **Stage 1, builder A** (Opus high, in a worktree): items 11 and 8, the model, record, exports and routes, with plain
   forms in today's rail.
   - It first runs P11 red-first.
   - Every new test is seen red on pristine `src/`.
   - Its notes go to disk under `docs/STATE/lodestar-2.4-build/wip/notes/session22/`.
2. **TEST BUILD 1** (items 8 and 11) goes to the operator early.
   - Built with `mk_test_build.sh`, labelled "2.8.0 TEST1 <date> <sha7>". The zip holds the pyz, `LODESTAR.bat` and the
     28 `tools/mpxj` files.
   - Before hand-over: diffed member by member, smoke-tested on py3.10, every checklist line run through the pyz itself,
     and the GitHub download hash matched.
   - PowerShell steps find the zip by wildcard (memory note: the browser renames downloads).
3. **Stage 2, builder B** (Opus high, worktree on stage 1's head): item 12, the shell, menus and panes, then render-verify
   in all four LODESTAR views (bright, dark, contrast, console) and no-script.
4. **Integrator** (Opus high), ONCE, on the stage-2 tree:
   - re-pins every byte and studio-state digest (`BASE_ONE_FILE`, `H_DIGESTS`, F3, `_MAIN_BYTES`, …);
   - proves the change with a **classified diff** against `290c518` (0 unclassified, the classifier shown to have teeth);
   - runs `tests/web/test_monolith_split_contract.py` and `tests/web/test_onepager_*` (Polaris²).
5. **ONE verifier** on the frozen stage tree.
   - **Opus, a recorded deviation**, if it starts before 2026-12-24 05:00Z. If it starts on or after the reset, I ask you
     for Fable's % first.
   - Justification, the same as ADR-0577 §2: build 3 adds **no number the engine computes**, and finish variance is
     excluded. LAW 1 items (marking always visible, the record always marking hand items) are covered by mutation tests.
   - **Stopping rule, written now, before any fix round:**
     - one loop: verify, fix (red-first), then re-verify the fix's diff plus the stage's LAW 1 and byte guards;
     - a finding seen only on constructed inputs (0 tracked rows or files) is **disclosed, not reopened**;
     - a finding on a tracked file or a LAW 1 guard **reopens** the stage.
   - **Stop contract:** every workflow return carries `lead_ruling_needed`. Only the exact empty string `""` continues;
     ANY other value ("None needed" included) stops the chain for my ruling. Fixers that change behaviour beyond their
     defect return STOP.
6. **TEST BUILD 2** (everything). **The operator's explicit PASS per checklist line is the merge gate.**
7. **Close-out** (the lead):
   - ADR-0580, plus amendments to ADR-0578 §12 and the README for finish variance;
   - `VERSION` 2.8.0 and package 1.0.324;
   - README "What changed in 2.8.0" and "Limits of 2.8";
   - DESIGN-SYSTEM §7c and USER-GUIDE;
   - state docs: HANDOFF rotation, SESSION-LOG, LESSONS, NEXT-SESSION-PROMPT (its "Highest ADR 0580. Version 1.0.324."
     line);
   - the wheel and nine installers rebuilt **LAST** (`git fetch --depth=6 origin 163d1942030851cae63bbf6cb50e8ed37795bb5a`,
     `SF_MPXJ_REF=` that sha);
   - CI: poll `gh run list --workflow ci.yml` and confirm on the head's check-runs that 27 of 27 passed;
   - the lead squash-merges;
   - the old branches named for you to delete on the Branches page, then verified with `git ls-remote`.
   - State docs are drafted in the scratchpad and pushed whole, true on their own (the memory note: you merge seconds
     after green).

**Statics on every commit:** ruff, ruff format, mypy, bandit, `node --check` per file, and `build_lodestar.py --check`. The
full suite runs in background chunks (≤2 parallel), and CI is the witness. Any `src/web` edit runs
`test_monolith_split_contract.py`, and every close-out runs `test_audit_20260923_doc.py` + `test_state_docs.py`.

## Ways this plan can fail, and what is built in against each
- **The hand items' record breaks 2.7 restores:** format 6 only when used, otherwise byte-identical. A test restores 2.7
  exports and pins 2.7's refusal of format 6 (as 2.6 / format 5 was).
- **Re-pinning hides a regression:** one integrator, a classified diff, a tampered-file teeth check.
- **The UI rewrite breaks no-script:** the existing no-script tests stay (`test_lodestar_studio_api.py:1007-1129`,
  `page_hygiene_browser`), and P8 is pinned as a browser test.
- **The budget runs out mid-stage:** one agent at a time; every agent's notes and WIP go to disk and the draft PR early;
  the workflow is resumable.
- **The operator's PASS covers the wrong tree:** each test build records its exact sha; a merged tree differing only by
  the version, ADR, docs and installers is stated as such.
- **A colour picker makes text unreadable:** a fixed 10-colour list with per-view tokens, checked by
  `test_onepager_bar_ink.py`, which is extended to the 10 lane tokens.
- **Scope creep:** lane re-ordering, item editing, hand items on Compare and finish variance are named as NOT in 2.8.

## Rough time (ranges; what could break them)
- Stage 1: 3–6 h (record format 6 across three carriers).
- Test 1: 1 h.
- Stage 2: 4–8 h (re-pointing the many rail-pinned tests).
- Integrator: 2–3 h.
- Verifier and loop: 3–6 h.
- Close-out: 2–3 h.
- CI rounds: ~3 h each (the browser job is the only witness for UI).

A context or usage limit means a hand-off to a fresh lead with a written prompt.

## Verification (end to end)
- Unit and red-first tests per decision above.
- render-verify: tier 1 studio-state HTML diffs, and tier 2 Chromium in four views plus no-script, through CI's
  `browser` job.
- The classified export diff.
- py3.10 smoke runs of both test pyz files.
- The operator's test checklists.
- CI 27 of 27 on the final head.

## Lead rulings during the build
- **R-A190-1 (2026-12-21, on builder B2's STOP):** the "1 items" → "1 item" fix (brief B-B point 6) is DROPPED (option a). It was the lead's
  own addition, not an operator request; the source line is frozen by ruling R-42 (`tests/web/test_onepager_source.py`,
  "the exports have always written … not ours to make grammatical"), and changing it would move export bytes on one-item
  lists in LODESTAR and Polaris². Disclosed in ADR-0580 / the README's limits instead.
- **R-A190-2 (2026-12-21, on the verifier's round 1, frozen tree 93e8e6b4; full return in VERIFY-A190-round1.json):**
  integrator: 8,006 export pairs IDENTICAL to 2.7.0 (0 unclassified), 115 states and H_CENSUS classified, 32/32 teeth.
  Verifier: 8 findings. Under the stopping rule written before the round: V1 (TEETH, LAW 1, tracked), V2 (TEETH,
  tracked TP4), V4 (PRODUCT, tracked example) and V5 (PRODUCT, tracked) REOPEN the stage. V3, V6, V7 (constructed
  inputs only) are disclosed AND fixed in the same round, which is cheap and harmless; they do not force another loop. V8
  (TEXT) is fixed. Ruling on V5: while the mark is OFF the source line drops "(N added by hand)" (operator answer 3: the
  option governs what the export SHOWS; the record, DATA and Excel still mark the items). Ruling on V6: refuse by name any
  character outside XML 1.0's Char production in a hand item's name and new-swimlane name. The same pre-existing gap in
  the slide Title (also in 2.7.0) is disclosed and goes to the backlog. Ruling on V7: a re-bind never targets a hand item,
  and a hand key is never re-bound by identity.
- **R-A190-3 (2026-12-21, at 94 % weekly usage):** the full Opus re-verifier was STOPPED (budget). In its place the lead re-applied
  the verifier's mutants on the fixed tree (`b3-fix` @ 6a2a02e3): M1 → 1 red by name, M16 → 7, M15 → 2; unmutated control 284/284;
  reports suite 3,699 passed (2 known pdfdetach). A recorded deviation for ADR-0580. Test build 2 PASS (11/11). The operator's
  NEW ask on line 6, White and Grey swimlane colours, is NOT built: White fails the 3:1 bar-on-ground floor on every white
  slide (Bright, print, PowerPoint, PDF); the lead asked the operator how White should look before building it. Close-out
  and the colours go to the next lead (NEXT-LEAD-PROMPT.md).
