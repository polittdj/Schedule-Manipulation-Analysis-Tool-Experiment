# Handoff — 2026-12-22 (LODESTAR 2.8.1 on PR #767: White and Grey swimlane backgrounds, "Pushed by / Why" on the Compare slide, the marking always in view · ADR-0581 · v1.0.325)

> **Next-session card (lead A192's choice; the operator left the order to the lead, 2026-12-22):** LODESTAR **2.9.0** = tasks in finish order ("waterfall"), a line between
> swimlanes, and task splits drawn → model **Opus 5.6**, effort **high**, **START IN PLAN MODE**, Ultracode **on** for the build stage, **Fable 5.2** (effort high) as the
> verifier while its week allows (ask the operator for its %). Then 2.10.0 (the three-tier timescale), 2.11.0 (moving tasks by hand), then Part E (Marco), then Part F (the .exe).
> The kickoff is `docs/STATE/lodestar-2.4-build/wip/notes/session23/NEXT-LEAD-PROMPT.md`. Close older lead sessions first.

> Written by lead A192 on `claude/wonderful-dijkstra-xfh7pf` (PR #767). CI's result and the merge are read off the pull request, never off this file.

STATUS (current) — Highest ADR on disk **ADR-0581**. Version **1.0.325** (pyproject; the wheel and the nine installers rebuilt from this tree). LODESTAR **2.8.1**
(`python lodestar/LODESTAR.pyz --version`). `main` was `932d0e8e` (#766) when this was written. QC-1 / QC-2 / QC-3 bind every session.

## What 2.8.1 did (ADR-0581 is the record)

1. **Swimlane background colour:** a light tint of its bar colour, White or Grey (`E2E2E2`), over the whole swimlane, on the page, in the PowerPoint, the PDF and print. The
   bars keep theirs, chosen in a second pane, **Bar and milestone colour** (2.8.0's "Swimlane colours"). Each pane has its own reset.
2. **"Pushed by / Why"** on the Compare slide and its exports: a switch, off by default. Unique IDs only.
3. **The marking always in view:** the switch, Undo, Redo and Quit from 1,440 down to 360 px; both marking bars pinned, so nothing covers one or pushes it out.
4. **Record format 7**, written only when a background or the switch is used; 2.8.0 refuses it by name.

## How it was checked

- QC-3: three plan attackers; 9 of 11 premises fell before the first edit, "record it in format 6" (the hand-off's own words) among them.
- **Lead:** 5,075 files and layouts of 1,015 slides identical to 932d0e8e with the options off.
- Fable 5.2, four rounds. Round 1 found a LAW 1 defect the builder and the lead had missed (the foot marking bar out of a narrow and short window). All closed or disclosed.
- The operator: test 1, nine of ten; test 2, **PASS, 5 of 5** (2026-12-22).

## Open at this writing — read each off the PR, not here

- CI on the close-out head; the squash-merge of #767 by the lead.
- **GitHub's macOS runners:** starved most of 2026-12-22 ("not acquired by Runner", 0 steps), so `main`'s own run for `932d0e8e` is red on that job alone, its one re-run spent. From 20:45Z they were
  back. `check` needs that job.
- **The operator's MS Project Task Path check** for ADR-0578's item 2: not received.

## NOT done — and where each is recorded

- **The operator's six One-Pager requests of 2026-12-22:** `session23/PART-G-ONEPAGER-REQUESTS.md`, verbatim, with the order above.
- **Parts E and F** (Marco, the .exe): `session22/NEXT-LEAD-PROMPT.md`.
- **Finish variance:** the operator's ruling 16 (2026-12-04), deferred by them on 2026-12-05. A numbers build of its own.
- **Backlog:** a control character in the slide Title breaks the PowerPoint (as in 2.7); the one-block (24 h) calendar ruler (ADR-0578 §8); with scripting off, a refused choice's sentence
  lies under its pane (ADR-0581 §7.9); the finished-part tones on pale grounds.
- **Old branches:** `claude/peaceful-pascal-8282le` can go; `claude/wonderful-dijkstra-xfh7pf` after the merge.
- Everything in the archive's top three sections still stands, except what 2.8.1 did.

---

# (prior) handoffs — archived

> The earlier handoff sections now live in **[HANDOFF-ARCHIVE.md](HANDOFF-ARCHIVE.md)** (newest-first,
> verbatim), and the full append-only per-session history is in **[SESSION-LOG.md](SESSION-LOG.md)**.
> Per ADR-0246 this file keeps ONLY the current STATUS section above, so the entire live handoff is
> small enough to read in full in one pass every session (and the SessionStart hook auto-injects it). When you
> write the next handoff, MOVE the current section to the top of `HANDOFF-ARCHIVE.md` (demote its
> heading to `(prior) Handoff`) and REPLACE the section above — do not stack another archived heading
> here. This single pointer is intentionally the only such heading in the file; the size guard enforces
> that.
