# Handoff — 2026-12-28 (#750) (POLARIS: ADR-0556's Java lookup is executed on Windows, by a job that runs whenever the lookup changes · pull request #750 · ADR-0556 · v1.0.340)

> **Next-session card:** the rest of the pull requests of 2026-12-04 (#748, #751, #753), in that order, then POLARIS as separate modules, then the One-Pager swap → model **Opus 5.6**, effort **extra high**,
> **START IN PLAN MODE** for the modules and the swap. LODESTAR 2.11.0 stays queued (`docs/STATE/lodestar-2.4-build/wip/notes/session28/NEXT-LEAD-PROMPT.md`); do not run it beside the One-Pager swap: both change LODESTAR.

> Written on `claude/magical-gauss-z6xlzq` (#750). CI's result and the merge are read off the pull request, never off this file.

STATUS (current) — Highest ADR on disk **ADR-0596**. Version **1.0.340** (unchanged: no product code). LODESTAR **2.10.1**, unchanged. `main` was `f2479c93` (#752) when this was written. QC-1 / QC-2 / QC-3 bind every session.

## What this did (ADR-0556 is the record)

- **ADR-0556 on Windows, executed:** `tools/java_lookup_census.py` plants a `java` in every place the lookup must not look, and `java-lookup-windows.yml` runs it on `windows-latest` under Python 3.11 and 3.13, with two deliberate breaks that must go red. It runs when the lookup, its tests, the census or the workflow change. No product code.
- **Not run on the operator's own PC,** by their ruling: GitHub's Windows machines are enough.

## How it was checked

- The census and its two deliberate breaks run on this pull request itself, on GitHub's Windows machines.

## NOT done — and where each is recorded

- ADR-0556's last section.
- **#748, #751, #753:** merged with `main` and tested on their branches; each lands in its turn.
- **The stress list S1 to S11 is closed** (`docs/STATE/stress-2026-12-27/README.md`). Found on the way and open: the solver finds the children of a summary by WBS only (ADR-0591, last section).
- **The operator's other asks of 2026-12-27** (POLARIS as separate modules, the One-Pager swap, the four proposals of the dry-run report) stand as the archive describes them, under 2026-12-27 (b).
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
