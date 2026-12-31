# Handoff — 2026-12-31 (Job 2, pull request 3) (POLARIS as separate modules: the quality family's 15 routes are in `web/routes_quality.py` · ADR-0602 · v1.0.349)

> **Next-session card:** the split's pull request 4 of `docs/STATE/polaris-split/PLAN.md` (the changes family) → model **Opus 5.6**, effort **extra high**. The plan is approved: build it as written, one pull request at a time.
> After its last pull request: the One-Pager swap, in **PLAN MODE** first. Moving tasks by hand stays queued, as **Marco 3.2.0** (`docs/STATE/lodestar-2.4-build/wip/notes/session28/NEXT-LEAD-PROMPT.md`); do not run it beside the swap: both change Marco.

> Written on `claude/youthful-planck-jyeddw`; the pull request is found by that branch. CI's result and the merge are read off the pull request, never off this file.

STATUS (current) — Highest ADR on disk **ADR-0602**. Version **1.0.349**. The standalone program is **Marco 3.1.1**. It stands on `main` @ `cb905699` (#790, merged 2026-12-31 08:21Z), whose own runs were in progress when this was written (CI #2439, installer-smoke #1062; #789's CI #2437 and installer-smoke #1060 were green). QC-1 / QC-2 / QC-3 bind every session.

## What this did (ADR-0602 is the record; ADR-0599 the method)

- **15 routes and 7 helpers moved, word for word:** ribbon, workbench, scorecards, drill, performance. `app.py`: 8,729 → 8,022 lines.
- The patch guard named a reader the plan had not: `/api/scorecards/buffer` calls `compute_sra` too, as `/api/sra` does, whose runs a speed test counts. That test is right as it is until the SRA routes move, and the guard's list says so.

## How a family is moved

1. `docs/STATE/polaris-split/move_family.py` cuts it out (its docstring says how); then `ruff check --fix` and `ruff format`.
2. By hand: `LAYER_ORDER` in `tests/web/test_monolith_split_contract.py`, the rows of `tests/guards/round_site_ledger.tsv`, and the patches that `tests/guards/test_app_patches_reach_their_reader.py` names.
3. `python tools/route_move_proof.py --base origin/main --python <pinned> --python <floor>`: about 100 seconds. It must end in HELD.
4. A reviewer who did not write it (two for margin, SRA and AI), the version, the wheel, the nine installers, one short ADR.

## NOT done — and where each is recorded

- Still in `app.py`: changes, schedule, margin, sra, ai, session; then the clean-up (the operator's call 4).
- What the archive's section "2026-12-30 (Job 1)" lists under "NOT done" stands: ADR-0561's limits, the two questions before Marco's kit goes to others, the installers as release assets, Marco's UTF-16 files and .exe.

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
