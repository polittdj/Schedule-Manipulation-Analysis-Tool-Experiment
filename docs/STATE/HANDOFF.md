# Handoff — 2026-12-27 (c) (POLARIS: undoing a duration change moves the finish it hid, also on crew-driven and started work · stress item S1 · ADR-0586 · v1.0.330)

> **Next-session card:** the rest of `docs/STATE/stress-2026-12-27/README.md` (S2 to S11, one pull request each, in order), then POLARIS as separate modules, then the One-Pager swap → model **Opus 5.6**, effort **extra high**,
> **START IN PLAN MODE** for the modules and the swap. LODESTAR 2.11.0 stays queued (`docs/STATE/lodestar-2.4-build/wip/notes/session28/NEXT-LEAD-PROMPT.md`); do not run it beside the One-Pager swap: both change LODESTAR.

> Written on `claude/busy-cannon-a1ie2m`; the pull request is found by that branch name. CI's result and the merge are read off the pull request, never off this file.

STATUS (current) — Highest ADR on disk **ADR-0586**. Version **1.0.330** (pyproject; the wheel and the nine installers rebuilt from this tree). LODESTAR **2.10.1**, unchanged. `main` was `58cb2a6e` (#771) when this was written. QC-1 / QC-2 / QC-3 bind every session.

**Pull request #772 comes first** (`claude/pensive-curie-rec7ub`, ADR-0585, v1.0.329: the DCMA link checks, CPLI, BEI and the critical path test). It holds the stress test's README and scripts and was open when this was written; that is why this tree has no ADR-0585. This branch was cut from `main`, shares no code with it, and has to merge `main` and rebuild the installers after it.

## What this did (ADR-0586 is the record)

1. **S1 proved, and wider than its row said.** /integrity, /evolution and Ask-the-AI undid a changed duration by rewriting the duration field. The solver does not read that field for a crew-driven or a started activity, so the page printed "no effect" about cuts that hid days. The same line stood in two modules.
2. **One rule for both**, `engine/duration_restore.py`: the same crew gets back the size the prior file recorded, another crew keeps its present share, started work gets its remaining back and never loses what was worked.
3. **The witness from MS Project itself:** Project4 → Project5, all changes undone, reads 51 working days, what that finish moved; it read 41.
4. **A0923-CPM-010 (U32) is closed** with it: its strict xfail marker is off.
5. Rows say what they left standing: "8 wd already worked are kept", or that a crew's leveling delay went back with the duration.

## How it was checked

- 17 of the first 22 tests red on `main`; each case that must move has a twin that must not. The oracle is the prior version's own CPM.
- An independent tester refuted the first version in six corners and the second in four; each was red before it was fixed. ADR-0586 has both rounds. Its own generator, with fresh seeds, on the final code: 10,345 right, 4 off, all with activities whose file leaves the remaining duration out (ADR-0586, last section).
- 60 deliberate breaks: 59 red by name, one that changes no result.

## NOT done — and where each is recorded

- ADR-0586's last section: a started activity with nothing recorded as left is placed before its Stop by the solver; moves inside non-working time read 0; 3 working days turned into 1 elapsed day get no row (S8).
- S2 to S11: confirmed red on `main` on 2026-12-27; their fixes are pull requests of their own.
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
