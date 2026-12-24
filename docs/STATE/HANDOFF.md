# Handoff — 2026-12-24 (LODESTAR 2.9.0 on PR #768: swimlanes in finish order like a waterfall, a line between swimlanes, MS Project's task splits drawn · ADR-0582 · v1.0.326)

> **Next-session card (lead A194's choice; the operator left the order to the lead, 2026-12-22):** LODESTAR **2.10.0** = the three-tier timescale, with calendar or fiscal years and a format
> for each tier → model **Opus 5.6**, effort **extra high**, **START IN PLAN MODE**, pictures before any code, Ultracode **on** for the build stage, **Fable 5.2** (effort high) as the
> verifier while its week allows (ask the operator for its %). Then 2.11.0 (moving tasks by hand), then Part E (Marco), then Part F (the .exe).
> The kickoff is `docs/STATE/lodestar-2.4-build/wip/notes/session25/NEXT-LEAD-PROMPT.md`. Close older lead sessions first.

> Written by lead A194 on `claude/tender-fermi-5b8l4g` (PR #768); lead A193 built it. CI's result and the merge are read off the pull request, never off this file.

STATUS (current) — Highest ADR on disk **ADR-0582**. Version **1.0.326** (pyproject; the wheel and the nine installers rebuilt from this tree). LODESTAR **2.9.0**
(`python lodestar/LODESTAR.pyz --version`). `main` was `efa90cea` (#767) when this was written. QC-1 / QC-2 / QC-3 bind every session.

## What 2.9.0 did (ADR-0582 is the record)

1. **Waterfall:** in a swimlane, tasks, milestones and risks run from the earliest finish to the latest, one a row; two a row only on a long list, and only for fewer slides or larger type.
   A flagged summary stands directly above the first of its own tasks.
2. **A line** between every two swimlanes: page, print, PowerPoint, PDF, Compare's CHANGE SUMMARY, and POLARIS²'s two One-Pager pages.
3. **Task splits:** a task whose recorded work stopped is drawn in pieces joined by dots, the finished part shaded on the pieces; on Compare the PRIOR outline is in its own pieces, without dots.
4. **Record format 8**, written only when a selected task has a split; 2.8.1 refuses it by name. `parents` and `unread` travel without a new number.

## How it was checked

- QC-3: four readers and four plan attackers; 12 premises fell before the first edit, more after (ADR-0582 §4). Pictures came before any code.
- **Lead:** 5,075 files and layouts of 1,015 deck cases identical to `efa90cea` with 2.8.1's rules put back, so nothing else moved.
- Two blind Opus rounds (four defects, all fixed) and a re-verify; then two Fable 5.2 verifiers on the finished tree, sent to what the others had not checked: no defect in the program. Two guards had holes (the marking on the three new Excel sheets; stops drawn on a Timeline of several
  schedules); both closed, tests only.
- The operator: test 1, **PASS, 10 of 10** (2026-12-24), the version line seen in a screenshot. `src/` has changed by the version line alone since.

## Open at this writing — read each off the PR, not here

- CI on the close-out head; the squash-merge of #768 by the lead.
- **GitHub's macOS runners** still starve at times ("not acquired by Runner", 0 steps ran). `check` needs that job; one re-run is the operator's standing OK.
- **The operator's MS Project Task Path check** for ADR-0578's item 2: not received.

## NOT done — and where each is recorded

- **2.10.0 and 2.11.0:** `session23/PART-G-ONEPAGER-REQUESTS.md`, verbatim. **Parts E and F** (Marco, the .exe): `session22/NEXT-LEAD-PROMPT.md`.
- **Finish variance:** the operator's ruling 16 (2026-12-04), deferred by them on 2026-12-05. A numbers build of its own.
- **Backlog of 2.9.0 (ADR-0582 §9):** V3-1 with ruling R-A193-27, V3-5, V2-7, the drawing time of a very long list, finished pieces faint in the dark views.
- **Older backlog:** a control character in the slide Title breaks the PowerPoint (as in 2.7); the one-block (24 h) calendar ruler (ADR-0578 §8); with scripting off, a refused choice's sentence
  lies under its pane (ADR-0581 §7.9).
- **Old branches:** `claude/tender-fermi-5b8l4g` after the merge.
- Everything in the archive's top three sections still stands, except what 2.9.0 did.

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
