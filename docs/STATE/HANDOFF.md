# Handoff — 2026-12-31 (Job 2, pull request 0) (POLARIS as separate modules: the instruments that prove a moved route changed nothing; no route has moved yet · ADR-0599 · v1.0.346)

> **Next-session card:** the split's pull request 1 of `docs/STATE/polaris-split/PLAN.md` (`web/routekit.py` and the trends family) → model **Opus 5.6**, effort **extra high**. The plan is approved: build it as written, one pull request at a time.
> After its last pull request: the One-Pager swap, in **PLAN MODE** first. Moving tasks by hand stays queued, as **Marco 3.2.0** (`docs/STATE/lodestar-2.4-build/wip/notes/session28/NEXT-LEAD-PROMPT.md`); do not run it beside the swap: both change Marco.

> Written on `claude/youthful-planck-jyeddw`; the pull request is found by that branch. CI's result and the merge are read off the pull request, never off this file.

STATUS (current) — Highest ADR on disk **ADR-0599**. Version **1.0.346** (this pull request ships nothing: tests, tools and documents). The standalone program is **Marco 3.1.1**. It stands on `main` @ `cd2f648c` (#787, the tool's own PATH, merged 2026-12-31 02:47Z), whose own runs were in progress when this was written (CI #2432, installer-smoke #1058, java-lookup-windows #13). QC-1 / QC-2 / QC-3 bind every session.

## What this did (ADR-0599 is the record)

- **`tools/route_move_proof.py`** compares two trees: every definition by its syntax tree, every name back to the same definition, every helper handed over, the route table, and 1,670 answers byte for byte. CI cannot run it (it needs the base tree and two FastAPI versions): its last line and both commit ids go into each pull request.
- **`tests/web/oracle_sequences.py`** clicks through each family in a fresh session. All 160 routes give a real answer to it; the old page comparison never sent 47 of the 50 POST routes.
- **`tests/web/route_families.tsv`** says which family each route belongs to, and a test holds it to the app.
- **Guards that would have gone blind** when the routes leave `app.py`: test patches that reach nobody, tests that read the source of one named file, walks over the routes with no floor.
- `CLAUDE.md` no longer says how many lines `app.py` has (A0923-DOC-001 is repaired).

## How a family is moved

1. `docs/STATE/polaris-split/move_family.py` cuts it out (its docstring says how); then `ruff check --fix` and `ruff format`.
2. By hand: `LAYER_ORDER` in `tests/web/test_monolith_split_contract.py`, the E501 list in `pyproject.toml`, the rows of `tests/guards/round_site_ledger.tsv`, and the patches that `tests/guards/test_app_patches_reach_their_reader.py` names.
3. `python tools/route_move_proof.py --base origin/main --python <pinned> --python <floor>`: about 100 seconds. It must end in HELD.
4. A reviewer who did not write it (two for margin, SRA and AI), the version, the wheel, the nine installers, one short ADR.

**Already written:** all nine moves and the clean-up, stacked on `claude/polaris-split-backup` with a map (`docs/STATE/polaris-split/backup/README.md` there). The proof HELD for each move at FastAPI 0.110.2 and 0.141.1 (257 definitions, 1,670 answers, none different) and independent reviewers said GO on each. They still land one pull request at a time.

## NOT done — and where each is recorded

- No route has moved. Order: trends, onepager, quality, changes, schedule, margin, sra, ai, session; then the clean-up (the operator's call 4).
- What the archive's top section lists under "NOT done" stands: ADR-0561's limits, the two questions before Marco's kit goes to others, the installers as release assets, Marco's UTF-16 files and .exe.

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
