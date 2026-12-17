# Handoff — 2026-12-17 (TOOLING, no behaviour change: CI turned red on unchanged code because mypy 2.5.0 rejects one line of `reports/onepager_compare.py`; and the installer build's shallow-clone guard passed blind inside a git worktree · no ADR · v1.0.320)

> **Next-session card (ADR-0564), for the next session on `main`:** model **Opus 5.5** · effort **high** · Ultracode
> **off** for a single fix, **on** for a build stage. Fable 5.2's week reset 2026-12-17 05:00Z: a LAW 1 or NUMBERS
> stage gets its Fable verifiers again.

> Written by lead A185 (session 19 of the LODESTAR 2.5 build) on `claude/sleepy-gates-hizd3z`, branched from `main` @
> `ad6bfebe`. CI's result is read off the pull request's checks, never off this file. The archive's top section is
> ADR-0568's (verbatim) — its disclosed limits and carried items still stand.

STATUS (current) — Highest ADR on disk **ADR-0568** (this change adds none: a typing fix and a guard repair decide
nothing). Version **1.0.320** (the wheel, the nine installers and `lodestar/LODESTAR.pyz` rebuilt; `SF_MPXJ_REF` =
163d1942…). Whether any of this is on `main` is read off `main`'s TREE, never off this sentence. QC-1 / QC-2 / QC-3
bind every session.

## What landed

- **mypy 2.5.0 (upstream, released after 2026-12-12; `pyproject` allows `mypy>=2,<3`)** infers `tags` in
  `onepager_compare._compare_logic` as a FIXED-length tuple and rejects its widening reassignment — CI's
  "Types (mypy, strict)" went red on #738 with no code change. Annotated `tuple[tuple[float, float], ...]` (type only).
  Measured: mypy 2.5.0 "Found 1 error" before, "Success" after; 2.3.1 "Success" both. Not capped below 2.5: the floor
  policy raises bounds, it does not hide a real check.
- **`tools/installer/build_installers.py` and its guard test read the clone's `shallow` file under
  `git rev-parse --git-dir`** — inside a git WORKTREE that is `.git/worktrees/<name>`, which holds no `shallow` file, so
  the graft-boundary refusal (DoD 117) passed blind there. Measured on #738: a rebuild in a worktree pinned the graft
  artifact `9d5541af…` instead of 163d1942… and `test_the_converter_pin_is_a_real_touch_not_a_shallow_graft_artifact`
  passed (3 passed); with `--git-common-dir` the same test went RED by name and the tool refused. Both now read the
  common dir.

## Carried forward

- Everything in the archive's top section (ADR-0568) stands: its disclosed limits, and **#738 merges `main`** next.
- **The operator's POLARIS print workaround** (Margins "Default", Size 100 %, page scrolled to the top, no chart in full
  screen, never "Selection only") is needed only on an install OLDER than v1.0.319: ADR-0568's fix is on `main` since #759.
- LODESTAR #738's own owed items stand in its rulings (session19/LEAD-RULINGS-A185.md on #738).

# (prior) handoffs — archived

> The earlier handoff sections now live in **[HANDOFF-ARCHIVE.md](HANDOFF-ARCHIVE.md)** (newest-first,
> verbatim), and the full append-only per-session history is in **[SESSION-LOG.md](SESSION-LOG.md)**.
> Per ADR-0246 this file keeps ONLY the current STATUS section above, so the entire live handoff is
> small enough to read in full in one pass every session (and the SessionStart hook auto-injects it). When you
> write the next handoff, MOVE the current section to the top of `HANDOFF-ARCHIVE.md` (demote its
> heading to `(prior) Handoff`) and REPLACE the section above — do not stack another archived heading
> here. This single pointer is intentionally the only such heading in the file; the size guard enforces
> that.
