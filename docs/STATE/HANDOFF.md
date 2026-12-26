# Handoff — 2026-12-26 (LODESTAR 2.10.0 on PR #769: up to three timeline rows, calendar or fiscal years, the file's % complete in one look · ADR-0583 · v1.0.327)

> **Next-session card (lead A196's choice; the operator left the order to the lead, 2026-12-22):** LODESTAR **2.11.0** = moving tasks by hand on the One-Pager, then "tidy up" → model **Opus 5.6**, effort **extra high**,
> **START IN PLAN MODE**, pictures before any code, Ultracode **on** for the build stage, **Fable 5.2** (effort high) as the last verifier while its week allows (ask the operator for its %). Then Part E (Marco), then Part F (the .exe).
> The kickoff is `docs/STATE/lodestar-2.4-build/wip/notes/session27/NEXT-LEAD-PROMPT.md`. Close older lead sessions first.

> Written by lead A196 on `claude/amazing-archimedes-78n7r7` (PR #769); lead A195 built all but the last stage. CI's result and the merge are read off the pull request, never off this file.

STATUS (current) — Highest ADR on disk **ADR-0583**. Version **1.0.327** (pyproject; the wheel and the nine installers rebuilt from this tree). LODESTAR **2.10.0**
(`python lodestar/LODESTAR.pyz --version`). `main` was `bee6f306` (#768) when this was written. QC-1 / QC-2 / QC-3 bind every session.

## What 2.10.0 did (ADR-0583 is the record)

1. **Timeline rows:** **Format ▸ Timescale…** gives up to three rows (years, half years, quarters, months, weeks, days), long or short, calendar years or October to September fiscal years. One Apply; each slide keeps its own.
2. **% complete:** the file's own number after the name of every bar in progress, tasks and summaries; **Hide % complete** takes number and finished part off (the exported file still holds them).
3. **One look:** the finished part has one colour in every swimlane, every letter and digit over its end stays whole, and the number is one small tag.
4. **Record format 9**, written only for a slide with its own rows or a hidden % complete; 2.9.0 and 2.8.1 refuse it by name.

## How it was checked

- QC-3: six readers and four plan attackers before the first edit; pictures before code (ADR-0583 §4).
- **Lead:** 1,174 cases of exports, record, layout and slides equal to 2.9.0 with no choice made (numbers off once they existed).
- Five blind Opus verifiers; every PRODUCT finding of theirs is fixed.
- The one look: 1,267 cases keep every layout key, record and Excel cell of the build before it.
- Fable 5.2, last: two agents, both PASS (24,374 dates and 1,849 percents of 26 real .mpp files, 0 wrong). One finding, a digit of a date lost on the end line in the PowerPoint and the PDF, was mended and checked by Fable again.
- The operator: test 1, every line passed, one wish (the one look); test 2, **PASS, 5 of 5** (2026-12-26), the PowerPoint in their own program included.

## Open at this writing — read each off the PR, not here

- CI on the close-out head; the squash-merge of #769 by the lead, then `main`'s own run.
- **GitHub's macOS runners** still starve at times ("not acquired by Runner", 0 steps ran). `check` needs that job; one re-run is the operator's standing OK.
- **The operator's MS Project Task Path check** for ADR-0578's item 2: not received.

## NOT done — and where each is recorded

- **2.11.0:** `session23/PART-G-ONEPAGER-REQUESTS.md`, item 4, verbatim. **Parts E and F** (Marco, the .exe): `session22/NEXT-LEAD-PROMPT.md`.
- **Finish variance:** the operator's ruling 16 (2026-12-04), deferred by them on 2026-12-05. A numbers build of its own.
- **Backlog of 2.10.0 (ADR-0583 §9):** V3-1, the demo's late preview, the Date window box's unsent dates, messages that go after 4.2 s, a lone surrogate to `/api/*`, a format 9 line written twice, three keyboard points.
- **Older backlog:** V2-7 and the drawing time of a very long list (ADR-0582 §9); a control character in the slide Title breaks the PowerPoint; the one-block (24 h) calendar ruler (ADR-0578 §8); with scripting off, a refused choice's sentence
  lies under its pane (ADR-0581 §7.9).
- **Old branches:** `claude/amazing-archimedes-78n7r7` after the merge.
- Everything in the archive's top three sections still stands, except what 2.10.0 did.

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
