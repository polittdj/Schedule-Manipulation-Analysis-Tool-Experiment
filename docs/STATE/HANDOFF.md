# Handoff — 2026-12-28 (#748) (POLARIS: an MSPDI file's text is established from its bytes or refused by name · pull request #748 · ADR-0558 · v1.0.341)

> **Next-session card:** the rest of the pull requests of 2026-12-04 (#751, #753), in that order, then POLARIS as separate modules, then the One-Pager swap → model **Opus 5.6**, effort **extra high**,
> **START IN PLAN MODE** for the modules and the swap. LODESTAR 2.11.0 stays queued (`docs/STATE/lodestar-2.4-build/wip/notes/session28/NEXT-LEAD-PROMPT.md`); do not run it beside the One-Pager swap: both change LODESTAR.

> Written on `claude/kind-dirac-rfs1tm` (#748). CI's result and the merge are read off the pull request, never off this file.

STATUS (current) — Highest ADR on disk **ADR-0596**. Version **1.0.341** (pyproject; the wheel and the nine installers rebuilt from this tree). LODESTAR **2.10.1**, unchanged. `main` was `0b12e7d8` (#750) when this was written. QC-1 / QC-2 / QC-3 bind every session.

## What this did (ADR-0558 is the record)

- **No garbled names:** a Microsoft Project XML file in UTF-16 without a mark, in Latin-1 or in windows-1252 showed its names garbled ('Café' as 'Caf�'), silently. Its text is now read only where the mark, the bytes and the declaration establish the encoding, and refused by name with the remedy elsewhere. Closes A0923-IMP-004.

## How it was checked

- Written and attacked on 2026-12-04; ADR-0558 has the record. Its tests were run on `main` as it is now before anything was landed, and were red there.

## NOT done — and where each is recorded

- ADR-0558's last section: which UTF-16 files LODESTAR takes is owed to a LODESTAR release.
- **#751, #753:** merged with `main` and tested on their branches; each lands in its turn.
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
