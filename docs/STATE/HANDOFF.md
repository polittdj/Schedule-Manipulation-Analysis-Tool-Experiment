# Handoff — 2026-12-27 (S4) (POLARIS: margin that has been used is not margin · stress item S4 · ADR-0589 · v1.0.333)

> **Next-session card:** the rest of the stress test (S5, S6, S7, S8, S9, S10, S11), one pull request each, on the branches `claude/stress-s…`, then POLARIS as separate modules, then the One-Pager swap → model **Opus 5.6**, effort **extra high**,
> **START IN PLAN MODE** for the modules and the swap. LODESTAR 2.11.0 stays queued (`docs/STATE/lodestar-2.4-build/wip/notes/session28/NEXT-LEAD-PROMPT.md`); do not run it beside the One-Pager swap: both change LODESTAR.

> Written on `claude/stress-s4-margin-left`; the pull request is found by that branch name. CI's result and the merge are read off the pull request, never off this file.

STATUS (current) — Highest ADR on disk **ADR-0589**. Version **1.0.333** (pyproject; the wheel and the nine installers rebuilt from this tree). LODESTAR **2.10.1**, unchanged. `main` was `0e6e6a79` (#775) when this was written. QC-1 / QC-2 / QC-3 bind every session.

## What this did (ADR-0589 is the record)

- **S4:** a 20-day margin of which 18 were used counted as 20, total and effective. Both count what is left, on the panel, the dashboard, the risk bounds and the zero-margin curve.
- **The solver** reads a zero override of a started activity as "nothing left": it ends where it would have resumed and waits for its predecessors. A stored zero is read as before.

## How it was checked

- The defect was red on `main` first, and each case that must be told has a twin that must not.
- An independent tester attacked the first version and the corrected one. ADR-0589 lists what fell.

## NOT done — and where each is recorded

- ADR-0589's last section.
- **S5, S6, S7, S8, S9, S10, S11** are coded and tested on their branches; each becomes a pull request of its own, in order. Take in `main` after each merge, then rebuild the installers.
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
