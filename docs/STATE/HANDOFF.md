# Handoff — 2026-12-28 (S8) (POLARIS: a date taken off, progress taken back and days hidden in another clock are told · stress item S8 · ADR-0593 · v1.0.337)

> **Next-session card:** the rest of the stress test (S9, S10, S11), one pull request each, on the branches `claude/stress-s…`, then POLARIS as separate modules, then the One-Pager swap → model **Opus 5.6**, effort **extra high**,
> **START IN PLAN MODE** for the modules and the swap. LODESTAR 2.11.0 stays queued (`docs/STATE/lodestar-2.4-build/wip/notes/session28/NEXT-LEAD-PROMPT.md`); do not run it beside the One-Pager swap: both change LODESTAR.

> Written on `claude/stress-s8-dates-and-progress-taken-back`; the pull request is found by that branch name. CI's result and the merge are read off the pull request, never off this file.

STATUS (current) — Highest ADR on disk **ADR-0593**. Version **1.0.337** (pyproject; the wheel and the nine installers rebuilt from this tree). LODESTAR **2.10.1**, unchanged. `main` was `3998fca8` (#779) when this was written. QC-1 / QC-2 / QC-3 bind every session.

## What this did (ADR-0593 is the record)

- **S8:** a deadline or constraint removed or moved later, a percent complete that fell, and 3 working days turned into 1 elapsed day left no finding. All three are told, and the last has its row in the per-change table.
- **On the operator's files:** four Large Test File activities went from 100 % to 0 %, one Must-Start-On was removed.

## How it was checked

- The defect was red on `main` first, and each case that must be told has a twin that must not.
- An independent tester attacked the first version and the corrected one. ADR-0593 lists what fell.

## NOT done — and where each is recorded

- ADR-0593's last section.
- **S9, S10, S11** are coded and tested on their branches; each becomes a pull request of its own, in order. Take in `main` after each merge, then rebuild the installers.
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
