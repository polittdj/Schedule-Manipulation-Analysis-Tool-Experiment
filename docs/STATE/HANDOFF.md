# Handoff — 2026-12-10 (PROCESS, no shipped code: `.claude/settings.json` gains a 1M-window entry for Fable 5.2, because ADR-0564's "Fable already defaults to 1M" did not hold on 2026-12-10; whether the entry takes effect in a NEW session is UNVERIFIED · ADR-0567 · v1.0.318)

> **Next-session card (ADR-0564), for the next session on `main`:** model **Opus 5.5** · effort **high** ·
> Ultracode **off** (a single fix) — **on** for a build stage. Why: unchanged from ADR-0564's routing. The first thing a
> Fable 5.2 session does is read `get_session` and write `max_tokens` here or in its first message: that settles
> ADR-0567's UNVERIFIED item.

> Written by a helper agent in the main checkout, branch `claude/quirky-bell-uuce65` from `main` @ `54c5c962`
> (ADR-0566's squash, v1.0.318); the lead of session A181 commits. The pull request is found by its branch name
> `claude/quirky-bell-uuce65`; CI's result is read off that pull request's checks, never off this file. The archive's top section is ADR-0566's (verbatim), and the
> campaign's open disclosures are carried UNCHANGED in the archived 2026-10-01 handoff and
> `docs/STATE/AUDIT-2026-09-23.md`.

STATUS (current) — Highest ADR on disk **ADR-0567**. Version **1.0.318**, unchanged: nothing under `src/`, `tests/`,
`lodestar/`, `tools/` or `00_REFERENCE_INTAKE/` changed, so no version bump, wheel or installer. Whether any of this is
on `main` is read off `main`'s TREE, never off this sentence. QC-1 / QC-2 / QC-3 bind every session.

## What this change is (ADR-0567)

- **One settings entry.** `.claude/settings.json`'s `modelSettings` gains
  `"claude-fable-5-2": {"autoCompactWindow": 1000000}`, beside `claude-opus-5-5` and `claude-sonnet-5-5` (ADR-0564
  decision 4). Nothing else in the file changed.
- **Why (measured by the lead of session A181, 2026-12-10).** A Fable 5.2 cloud session created at 13:00Z from `main` @
  `54c5c962` began with `get_session` reporting `max_tokens` 400,000 and `autocompact_state` {`effective_window`
  380,000, `threshold` 367,000, `source` "experiment", `enforced` true}; it reached 72 % of that wall (264,623 of
  368,000) within about 90 minutes, before any build work. After `/autocompact 1m`, it read `max_tokens` 1,000,000,
  `threshold` 901,600, `effective_window` 980,000, `source` "settings" — written only into that container's own
  `~/.claude/settings.json`, which does not outlive the session. The operator then ruled "keep autocompact for all
  models at 1M" and answered "5 yes" to adding Fable 5.2 to the repo's settings.
- **ADR-0564's parenthesis is corrected.** "(Fable already defaults to 1M)" did not hold on 2026-12-10; ADR-0564's own
  file is left as written (ADR-0564 amended ADR-0240 the same way: by a new ADR that names the old one, the old file untouched).

## UNVERIFIED (ADR-0567)

- **Whether a project-file `modelSettings` entry for `claude-fable-5-2` beats the "experiment" source in a NEW cloud
  session.** Not tested. The next Fable 5.2 session's first `get_session` settles it: `max_tokens` 1,000,000 means the
  entry won; 400,000 means it did not, and the operator types `/autocompact 1m` as before.
- ADR-0564's own UNVERIFIED items (a cloud session honouring the project file's `modelSettings` at all; Sonnet 5.5
  taking a 1M window) are not settled by this change.

## Not touched

- **LODESTAR build PR #738** is in stage E under the lead of session A181 and is NOT touched by this pull request.
- `CLAUDE.md` and `.claude/skills/` state no "Fable already defaults to 1M" premise (grepped); only ADR-0564 does.

## Gate (this change)

Docs and one JSON setting only. The gate run for it, and its results, are in SESSION-LOG's ADR-0567 entry. CI's result is read off the
pull request's checks, never off this file.

# (prior) handoffs — archived

> The earlier handoff sections now live in **[HANDOFF-ARCHIVE.md](HANDOFF-ARCHIVE.md)** (newest-first,
> verbatim), and the full append-only per-session history is in **[SESSION-LOG.md](SESSION-LOG.md)**.
> Per ADR-0246 this file keeps ONLY the current STATUS section above, so the entire live handoff is
> small enough to read in full in one pass every session (and the SessionStart hook auto-injects it). When you
> write the next handoff, MOVE the current section to the top of `HANDOFF-ARCHIVE.md` (demote its
> heading to `(prior) Handoff`) and REPLACE the section above — do not stack another archived heading
> here. This single pointer is intentionally the only such heading in the file; the size guard enforces
> that.
