# Handoff — 2026-12-28 (S11) (POLARIS: six small false statements corrected · stress item S11 · ADR-0596 · v1.0.340)

> **Next-session card:** the five pull requests of 2026-12-04 (#752, #750, #748, #751, #753, in that order, by the session that landed S2 to S11), then POLARIS as separate modules, then the One-Pager swap → model **Opus 5.6**, effort **extra high**,
> **START IN PLAN MODE** for the modules and the swap. LODESTAR 2.11.0 stays queued (`docs/STATE/lodestar-2.4-build/wip/notes/session28/NEXT-LEAD-PROMPT.md`); do not run it beside the One-Pager swap: both change LODESTAR.

> Written on `claude/stress-s11-small-false-verdicts`; the pull request is found by that branch name. CI's result and the merge are read off the pull request, never off this file.

STATUS (current) — Highest ADR on disk **ADR-0596**. Version **1.0.340** (pyproject; the wheel and the nine installers rebuilt from this tree). LODESTAR **2.10.1**, unchanged. `main` was `bf7378d8` (#782) when this was written. QC-1 / QC-2 / QC-3 bind every session.

## What this did (ADR-0596 is the record)

- **S11:** a date with room left is not what holds an activity; a start within the link's lead is in sequence; inactive work is not work to go; nobody tested is N/A, not PASS; staleness ends at 100 %; a renamed resource edited no booking.

## How it was checked

- The defect was red on `main` first, and each case that must be told has a twin that must not.
- An independent tester attacked the first version and the corrected one. ADR-0596 lists what fell.

## NOT done — and where each is recorded

- ADR-0596's last section.
- **The five pull requests of 2026-12-04** (#752, #750, #748, #751, #753) are merged with `main` and tested locally, not pushed yet; each lands in its turn (`docs/STATE/stress-2026-12-27/landing/`). Their defects are still live on `main`.
- **The stress list is closed.** Found on the way and open: the solver finds the children of a summary by WBS only (ADR-0591, last section).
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
