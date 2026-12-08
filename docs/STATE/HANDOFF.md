# Handoff — 2026-12-08 (the build process is routed, capped and measured; the rule documents agree again · ADR-0564 · v1.0.313)

> **A process and rule-text change, authorised by the operator** in session A178 (2026-12-08 ~15:30Z, answering the
> eleven items of the rules audit "1Y 2Y 3Y 4Y 5Y 6Y 7Y 8Y 9Y 10Y 11Y"). Branch `claude/modest-davinci-vttuyi` from
> `main` @ `c04193ae` (#754's squash). Nothing under `src/` changed. The previous section (ADR-0563's hotfix) is now
> the archive's top, verbatim, demoted.

STATUS (current) — branch `claude/modest-davinci-vttuyi`, its own pull request from `main` (a process change goes in its
own pull request, ADR-0564). Highest ADR on disk **ADR-0564**. Version **1.0.313**, unchanged (no file under `src/`
changed, so no wheel, installer or LODESTAR rebuild). Whether any of this is on `main` is read off `main`'s TREE, never
off this sentence. QC-1 / QC-2 / QC-3 bind every session.

## What ADR-0564 decided (read the ADR for the evidence)

A model per agent (lead Opus 5.5, the strongest model for a parity / engine / testimony / CUI session; builders and attackers Opus high; the first verifier on the strongest model, because the A/B replay failed its gate (2026-12-08); the one second verifier Fable high on
numbers or LAW 1 stages, else Opus high; text-or-test-only fixes Sonnet under an anti-weakening check; chores Sonnet;
the A/B replay that gated the first verifier's move to Opus failed its gate, 2026-12-08) · one verify-fix-reverify loop, LAW guards re-run, survivors
reopen the stage, a costed backlog · STOP, not RECORD, and a `lead_ruling_needed` field that stops the chain · a
next-session card · a 1M window and idle compaction off (`.claude/settings.json`) · the token guardian off every turn
(the operator's own preference line) · gates that match CI · logs archived by month later · the rule conflicts fixed ·
the lead session merges · no agent tool call over ~4.5 min.

## What landed here

- **CLAUDE.md:** the model routing and the verify loop as two subsections of the Model & audit protocol (the operator's
  directive and its file pointer kept); the Commands gate line says when each part runs; QC-2 gains the ADR's
  logs-over-256-KB sentence (every clause `tests/test_standing_rules.py` pins still passes); who merges; a long-running
  build PR takes merge commits only; lesson timing against the stop hook; the qc-checker never runs beside a frozen-tree
  measurement.
- **Skills and agents:** qc-checker lints `ruff check .`; session-close and steward state the check set CI posts now
  (11 on an installer PR, 9 otherwise, counted from `ci.yml` and `installer-smoke.yml`); full-gate's CI model (the
  browser census, ADR-0418; pyproject's ruff bound; no stale parity count) and its gate timing; steward's who-merges;
  `.claude/agents/README.md`'s frozen-tree line; `tests/README.md` agrees with ADR-0152.
- **Tests:** A0923-TST-002, -004 and -005 lose their strict xfail and stand as pins (each RED on the old text in a scratch
  copy, GREEN here, mutants red by name); a new guard `tests/guards/test_no_merge_leftovers.py` (no tracked `*.orig` /
  `*.rej`; RED on an injected path, an empty-population control and two rule mutants).
- **`docs/STATE/NEXT-SESSION-PROMPT.md`:** the next-session card at its top; HANDOFF's STATUS is the live truth on
  `main`, and a build branch's lead prompt governs only that branch's build.
- **`.claude/settings.json`** (decisions 4 and 5): `modelSettings` 1M for Opus 5.5 and Sonnet 5.5, a SessionStart
  `compact` matcher, `idleCompaction: false`.

## Deferred, by decision

- **The `node --check` lines and A0923-TST-001** — open PR #752 (ADR-0560) owns them; untouched here.
- **The month archive of SESSION-LOG / HANDOFF-ARCHIVE / LESSONS Part VIII** — one lead commit after the open pull
  requests that edit them (#748, #750 to #753) merge or close.
- **Conflict 15's guard** (every copy of the gate command list equal to CLAUDE.md's) — after #752 lands.
- **Item 10** (installers and `LODESTAR.pyz` as release assets) — its own ADR after LODESTAR 2.5 ships.
- **UNVERIFIED** (ADR-0564's own list): that a cloud session honours `modelSettings` / `idleCompaction`; Sonnet 5.5's
  1M window; the savings estimates.

## For the merge

- Every open pull request rotates these state documents, so whichever lands second re-rotates (the documented way).
- #750 appends lines right after the check-count sentences this branch rewrites in session-close §8 and steward §2:
  a textual conflict; keep both (its lines add `java-lookup-windows.yml`, path-filtered, which does not change the
  11 / 9 counts).

# (prior) handoffs — archived

> The earlier handoff sections now live in **[HANDOFF-ARCHIVE.md](HANDOFF-ARCHIVE.md)** (newest-first,
> verbatim), and the full append-only per-session history is in **[SESSION-LOG.md](SESSION-LOG.md)**.
> Per ADR-0246 this file keeps ONLY the current STATUS section above, so the entire live handoff is
> small enough to read in full in one pass every session (and the SessionStart hook auto-injects it). When you
> write the next handoff, MOVE the current section to the top of `HANDOFF-ARCHIVE.md` (demote its
> heading to `(prior) Handoff`) and REPLACE the section above — do not stack another archived heading
> here. This single pointer is intentionally the only such heading in the file; the size guard enforces
> that.
