# Handoff — 2026-12-31 (Job 2, pull request 6) (POLARIS as separate modules: the margin family's 12 routes are in `web/routes_margin.py` · ADR-0605 · v1.0.352)

> **Next-session card:** the split's pull request 7 of `docs/STATE/polaris-split/PLAN.md` (the sra family) → model **Opus 5.6**, effort **extra high**. The plan is approved: build it as written, one pull request at a time.
> After its last pull request: the One-Pager swap, in **PLAN MODE** first. Moving tasks by hand stays queued, as **Marco 3.2.0** (`docs/STATE/lodestar-2.4-build/wip/notes/session28/NEXT-LEAD-PROMPT.md`); do not run it beside the swap: both change Marco.

> Written on `claude/youthful-planck-jyeddw`; the pull request is found by that branch. CI's result and the merge are read off the pull request, never off this file.

STATUS (current) — Highest ADR on disk **ADR-0605**. Version **1.0.352**. The standalone program is **Marco 3.1.1**. It stands on `main` @ `76959060` (#793, merged 2026-12-31 12:55Z), whose own runs were in progress when this was written (CI #2445, installer-smoke #1068). QC-1 / QC-2 / QC-3 bind every session.

## What this did (ADR-0605 is the record; ADR-0599 the method)

- **12 routes and 2 helpers moved, word for word:** margin, EVM, resources. `app.py`: 5,937 → 5,208 lines.
- Four helpers that turn the session into SRA inputs (`_ssi_three_point`, `_schedule_branches`, `_schedule_conditionals`, `_correlation_spec`) are used by this family and by SRA. They need the engine's SRA types and no route, so they went down to `web/ssi.py`, beside the run they feed, and not into the kit.
- Six rows of the rounding ledger.

## How a family is moved

1. `docs/STATE/polaris-split/move_family.py` cuts it out (its docstring says how); then `ruff check --fix` and `ruff format`.
2. By hand: `LAYER_ORDER` in `tests/web/test_monolith_split_contract.py`, the rows of `tests/guards/round_site_ledger.tsv`, and the patches that `tests/guards/test_app_patches_reach_their_reader.py` names.
3. `python tools/route_move_proof.py --base origin/main --python <pinned> --python <floor>`: about 100 seconds. It must end in HELD.
4. A reviewer who did not write it (two for margin, SRA and AI), the version, the wheel, the nine installers, one short ADR.

## NOT done — and where each is recorded

- Still in `app.py`: sra, ai, session; then the clean-up (the operator's call 4).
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
