# ADR-0567 — Fable 5.2 is added to the repo's 1M-window settings: ADR-0564's "Fable already defaults to 1M" did not hold on 2026-12-10

**Status:** Accepted · **Date:** 2026-12-10 · **Amends:** ADR-0564 decision 4 (its parenthesis "Fable already defaults
to 1M" is corrected below; ADR-0564's own file is left as written) · **Authorised by:** the operator, session A181,
2026-12-10: "keep autocompact for all models at 1M", and "5 yes" to the question whether to add Fable 5.2 to the
repo's settings.

## Context — what was measured

ADR-0564 decision 4 reads: ".claude/settings.json commits modelSettings with autoCompactWindow: 1000000 for
claude-opus-5-5 and claude-sonnet-5-5 (Fable already defaults to 1M)". The lead of session A181 measured the
following on 2026-12-10:

1. A Fable 5.2 cloud session, created 2026-12-10 13:00Z from `main` @ `54c5c962`, began with `get_session`
   reporting `context_usage.max_tokens` **400,000** and `autocompact_state` {`effective_window` 380,000,
   `threshold` 367,000, `source` "experiment", `enforced` true}. So Fable 5.2 did not start at 1M that day, and the
   400,000 came from a source named "experiment", not from a setting in the repo.
2. That session reached 72 % of that wall (264,623 of 368,000) within about 90 minutes, before any build work.
3. After the operator typed `/autocompact 1m`, `get_session` reported `max_tokens` 1,000,000, `threshold` 901,600,
   `effective_window` 980,000, `source` "settings". The command had written
   `{"modelSettings": {"claude-fable-5-2": {"autoCompactWindow": 1000000}}}` into the **container's own**
   `~/.claude/settings.json`, which does not outlive the session (ADR-0564's Context bullet "`/autocompact 1m` does not last": the command
   is written only to the container's user settings).
4. The operator then typed `/autocompact keep all` (the app answered "Kept 1M · models on auto set to 1M") and said:
   "keep autocompact for all models at 1M". Asked "Add Fable 5.2 to the repo's settings so new sessions start at 1M?
   ... I can't promise it works — I haven't verified a repo setting beats whatever set the 400k", the operator
   answered "5 yes".

## Decision

1. **One settings entry.** `.claude/settings.json`'s `modelSettings` gains
   `"claude-fable-5-2": {"autoCompactWindow": 1000000}`, beside the two ADR-0564 put there
   (`claude-opus-5-5`, `claude-sonnet-5-5`). Nothing else in the file changes.
2. **ADR-0564 decision 4 is corrected.** The parenthesis "(Fable already defaults to 1M)" did not hold on 2026-12-10;
   what was observed that day is the 400,000 start above, under the source "experiment". A
   default stated without a measurement is a claim about one day — and ADR-0564's own Context already said, in the bullet
   "`/autocompact 1m` does not last", that every new cloud session started at the 400k default; nobody set that bullet beside
   the parenthesis. ADR-0564's file is not edited. No earlier ADR carries an "amended by" line (two carry a later
   "superseded by" pointer in their status line: ADR-0108 and ADR-0407); this ADR follows ADR-0564's own practice — it
   amends ADR-0240, whose file carries no pointer to it.

## Consequences

- If a project-file `modelSettings` entry is honoured by a new cloud session for Fable 5.2, new sessions start at 1M
  and the operator no longer has to type `/autocompact 1m` per session.
- If it is not, nothing breaks: a session starts at the 400,000 window as before and the operator types
  `/autocompact 1m` as before.
- A new Fable model id (a later version than 5.2) is not covered by this entry; it needs its own line, or a session
  that reads `get_session` first and finds the window at the start.
- No shipped code changed: nothing under `src/`, `tests/`, `lodestar/`, `tools/` or `00_REFERENCE_INTAKE/`; version
  stays 1.0.318; no wheel and no installer rebuilt. LODESTAR build PR #738 (stage E, lead A181) is not touched.

## UNVERIFIED

- **Whether a project-file `modelSettings` entry for `claude-fable-5-2` beats the "experiment" source in a NEW cloud
  session.** It has not been tested: the 400,000 start was measured, and what set it was named only as "experiment".
  The first `get_session` of the next Fable 5.2 session settles it. If `max_tokens` still reads 400,000, the entry
  did not win, and the operator types `/autocompact 1m` as before. Until that session is read, this ADR claims only
  that the entry is committed, not that it takes effect.
- ADR-0564's own UNVERIFIED items (that a cloud session honours the project file's `modelSettings` at all; that
  Sonnet 5.5 takes a 1M window) are not settled by this change.
