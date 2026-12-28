# Handoff — 2026-12-28 (Marco 3.1.0) (a summary's bar is black up to the status date, or to the first work left undone under it · ADR-0598 · v1.0.345)

> **Next-session card:** when this is merged, POLARIS as separate modules, then the One-Pager swap → model **Opus 5.6**, effort **extra high**,
> **START IN PLAN MODE** for both. Moving tasks by hand stays queued, as **Marco 3.2.0** (the kickoff that calls it LODESTAR 2.11.0: `docs/STATE/lodestar-2.4-build/wip/notes/session28/NEXT-LEAD-PROMPT.md`); do not run it beside the One-Pager swap: both change Marco.

> Written on `claude/lucid-ritchie-sht2g0`; the pull request is found by that branch. CI's result and the merge are read off the pull request, never off this file. **It merges only on the operator's own PASS.**

STATUS (current) — Highest ADR on disk **ADR-0598**. Version **1.0.345**. The standalone program is **Marco 3.1.0**. It stands on Marco 3.0.0 (#784, ADR-0597), which the operator passed on 2026-12-28. QC-1 / QC-2 / QC-3 bind every session.

## What this did (ADR-0598 is the record)

- **The operator's rule,** in their words: with all work left of the status date updated, the black part of a summary goes up to the status date; with a task under it left undone in the past, it stops there.
- **A summary's own Stop is never used:** MS Project stores the earliest of its tasks' there (UID 6528: 58 % complete, and 14 % black by it). The number beside the bar stays the file's own, so the two can differ; the manual says why, with a picture.
- **The legend** says "Shaded: work done" on every slide. The operator had settled the older words ("through the Stop date"), which are not true of a summary; they were told.

## How it was checked

- 531 summaries in progress of 12 files, and 60 rigged ones, by a second model with a reader of its own: 0 wrong. 3.0.0 against 3.1.0 on 15 sessions: nothing else moved. 120 restores over three versions. The branches by hand: `tests/lodestar/test_lodestar_summary_black.py`; the oracle: `percent_oracle.black()`.

## NOT done — and where each is recorded

- ADR-0598 §5: MS Project's own "Summary Progress" bar, inserted projects and external tasks, other browsers, paper.
- **For the operator, before the kit goes to others:** may the picture ship in a NASA tool, and is the name free to use (ADR-0597 §4).
- **Two small things of Marco's:** which UTF-16 MSPDI files it takes (ADR-0558), and the PATH `shortcut.py` hands on (ADR-0561, "At the landing"). **The .exe** (Part F, `docs/STATE/lodestar-2.4-build/wip/notes/session22/NEXT-LEAD-PROMPT.md`).
- Everything in the archive's top sections still stands, except what this did.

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
