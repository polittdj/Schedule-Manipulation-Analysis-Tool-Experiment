# Handoff — 2026-12-30 (Job 1) (POLARIS and Marco clean their own PATH once at startup, so no planted program runs when the browser opens · ADR-0561 · v1.0.346 · Marco 3.1.1)

> **Next-session card:** POLARIS as separate modules, pull request 0 of `docs/STATE/polaris-split/PLAN.md` (the operator approved that plan, with all four of its calls, on 2026-12-30) → model **Opus 5.6**, effort **extra high**. The plan mode is behind us: build it as written, one pull request at a time.
> After its eleven pull requests: the One-Pager swap, in **PLAN MODE** first. Moving tasks by hand stays queued, as **Marco 3.2.0** (`docs/STATE/lodestar-2.4-build/wip/notes/session28/NEXT-LEAD-PROMPT.md`); do not run it beside the swap: both change Marco.

> Written on `claude/youthful-planck-jyeddw`; the pull request is found by that branch. CI's result and the merge are read off the pull request, never off this file.

STATUS (current) — Highest ADR on disk **ADR-0598**. Version **1.0.346**. The standalone program is **Marco 3.1.1**. It stands on `main` @ `d20db743` (#786, Marco 3.1.0), whose own runs were green (CI #2429, installer-smoke #1055). QC-1 / QC-2 / QC-3 bind every session.

## What this did (ADR-0561, "The operator's decision of 2026-12-30", is the record)

- **The operator chose option (a)** and approved two additions: on Windows, where a clean PATH closes nothing, POLARIS opens the page with Windows' own opener alone; and the start lines run Python with `-P`.
- **`clean_own_path()`** runs at the top of both programs' `main()`. The notice of the folders passed over still names them (`path_as_written()`).
- **Marco 3.1.1** closes the corner ADR-0561 had left open (`shortcut.py`'s PATH). No picture was taken again (they show 3.1.0 in the footer) and no kit zip was made: the operator asks for one if they want it.
- ADR-0598's Status is **Accepted** now.

## How it was checked

- `tests/test_browser_door.py` STARTS both programs in a folder of planted ones, on three systems: 38 failed, 4 passed on `main`; 23 deliberate breaks of the fix, each red by name.
- An independent review could not get a planted program to run, but slipped eight faults past the tests; they are caught now.
- The premises of the split were run too, before any edit: 1,199 pages of `main` equal to themselves at FastAPI 0.110.2 and 0.141.1 (about 40 seconds a run), and one family moved in a scratch copy with the same routes and pages.

## NOT done — and where each is recorded

- ADR-0561's limits: a relative `BROWSER` on Linux and macOS; a `PYTHONPATH` with an empty entry (`-E` would close it: the operator's call); Python found by its bare name in `Marco.bat`, `marco.sh` and `packaging/`; the installers' own `-m` steps.
- **For the operator, before the kit goes to others:** may the picture ship in a NASA tool, and is the name free to use (ADR-0597 §4).
- **Overdue:** ADR-0564 decision 10, the installers as release assets (about 8 MB stay in git with every `src/` change). The operator knows; after the split.
- **Of Marco's:** which UTF-16 MSPDI files it takes (ADR-0558). **The .exe** (Part F, `docs/STATE/lodestar-2.4-build/wip/notes/session22/NEXT-LEAD-PROMPT.md`).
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
