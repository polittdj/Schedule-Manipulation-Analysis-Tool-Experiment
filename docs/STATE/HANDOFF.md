# Handoff — 2026-12-21 (LODESTAR 2.8.0, build 3 of 3, on PR #766: tasks and milestones added by hand, swimlane colours you choose, a title bar with menus · ADR-0580 · v1.0.324)

> **Next-session card (lead A191's choice):** LODESTAR **2.8.1** = Parts B and D of
> `docs/STATE/lodestar-2.4-build/wip/notes/session22/NEXT-LEAD-PROMPT.md` (White and Grey swimlane backgrounds; "Pushed by /
> Why" as an option on the slide and exports) → model **Opus 5.6**, effort **high**, **START IN PLAN MODE**, Ultracode
> **on** for the build stage, **Fable 5.2** (effort high) as the verifier while its week allows. Then Part E (the rename to Marco
> with the operator's robot logo), then Part F (one .exe that installs everything), each a build of its own. Close older lead
> sessions first.

> Written by lead A191 on `claude/peaceful-pascal-8282le` (PR #766). CI's result and the merge are read off the pull request, never
> off this file.

STATUS (current) — Highest ADR on disk **ADR-0580**. Version **1.0.324** (pyproject; the wheel and the nine installers
rebuilt from this tree). LODESTAR **2.8.0** (`python lodestar/LODESTAR.pyz --version`). `main` was `290c518` (#765) when this
was written. QC-1 / QC-2 / QC-3 bind every session.

## What build 3 did (ADR-0580 is the record)

1. **Item 8 — tasks and milestones added by hand**, on the Timeline. Held apart from the schedule (`st.onepager_manual`), merged
   at draw time; no Unique ID; at most 50; a new swimlane is drawn last. A dashed outline marks them, and Format can hide the mark on
   the slide, PowerPoint and PDF. The record, DATA and Excel always mark them.
2. **Item 11 — swimlane colours.** The screen now paints the exports' ten colours; a choice follows the swimlane's name.
3. **Item 12 — the title bar and six menus.** Only required fields stay beside the slide; the marking switch is never in a menu.
4. **A stronger band.** The swimlane's colour across the chart is 16 % (was 7 %) and its name block 28 % (was 16 %), on the page, in the
   PowerPoint and in the PDF: the operator's report on test 2.
5. **Record format 6**, written only when a hand item or a chosen colour exists; 2.7.0 refuses it by name. Without one, the Excel export
   and the record are byte for byte 2.7.0's, and the PowerPoint and PDF differ only by the two tints.

## How it was checked

- QC-3 on the pristine tree: P2, P3, P4, P5, P6, P7 and P9 fell (P10 in part) and the plan was changed.
- Verifier round 1 (Opus): 8 findings, all fixed (rulings R-A190-1..3).
- After the weekly reset, one Fable 5.2 re-verifier on the tree of test 2: all eight fixes hold; its own gaps closed. An Opus re-verifier on the
  band change: 6 findings, 5 fixed, 1 accepted.
- 761-case population: with 2.7's two tints put back, every export is byte for byte test 2's (2,283 of 2,283).
- The operator's **PASS on tests 1, 2 (11 of 11 lines) and 3** (7 of 7 lines, 2026-12-21).

## Open at this writing — read each off the PR, not here

- CI on the close-out head; the squash-merge of #766 by the lead.
- **The operator's MS Project Task Path check** for ADR-0578's item 2: not received.

## NOT done — and where each is recorded

- **Finish variance** is the operator's ruling 16 (2026-12-04), deferred by them on 2026-12-05. It was never one of the 12-18
  requests (earlier handoffs said so wrongly). A numbers build of its own.
- **Parts B, D, E and F** of NEXT-LEAD-PROMPT.md (above; Part C is done).
- **The marking switch is out of view in a window narrower than about 1,200 px** (2.7: 1,240; Ctrl+K has it): owed in 2.8.1 (LAW 1 control).
- **Backlog:** a control character in the slide Title breaks the PowerPoint (as in 2.7); the engine's one-block (24 h) calendar
  ruler (ADR-0578 §8).
- **Old branches:** A188's three `claude/lodestar-2-7-*` branches are gone from the remote (`git ls-remote`, 2026-12-21).
  `claude/peaceful-pascal-8282le` can go after the merge.
- Everything in the archive's top three sections (2.7.0's, 2.6.0's and 2.5.0's NOT-done lists) still stands, except what 2.8.0 did.

# (prior) handoffs — archived

> The earlier handoff sections now live in **[HANDOFF-ARCHIVE.md](HANDOFF-ARCHIVE.md)** (newest-first,
> verbatim), and the full append-only per-session history is in **[SESSION-LOG.md](SESSION-LOG.md)**.
> Per ADR-0246 this file keeps ONLY the current STATUS section above, so the entire live handoff is
> small enough to read in full in one pass every session (and the SessionStart hook auto-injects it). When you
> write the next handoff, MOVE the current section to the top of `HANDOFF-ARCHIVE.md` (demote its
> heading to `(prior) Handoff`) and REPLACE the section above — do not stack another archived heading
> here. This single pointer is intentionally the only such heading in the file; the size guard enforces
> that.
