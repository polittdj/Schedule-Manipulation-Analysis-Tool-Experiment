# Handoff — 2026-12-27 (LODESTAR 2.10.1 on PR #771: the page says what an exported file still holds, the Restore box promises only what comes back, LODESTAR.bat starts only a real Python · ADR-0584 · v1.0.328)

> **Next-session card (the operator left the order to the lead, 2026-12-22):** LODESTAR **2.11.0** = moving tasks by hand on the One-Pager, then "tidy up" → model **Opus 5.6**, effort **extra high**,
> **START IN PLAN MODE**, pictures before any code, Ultracode **on** for the build stage, **Fable 5.2** (effort high) as the last verifier while its week allows (ask the operator for its %). Then Part E (Marco), then Part F (the .exe).
> The kickoff is `docs/STATE/lodestar-2.4-build/wip/notes/session28/NEXT-LEAD-PROMPT.md`. Close older lead sessions first.

> Written by lead A197 on `claude/upbeat-cori-q5zp6f` (PR #771). CI's result and the merge are read off the pull request, never off this file.

STATUS (current) — Highest ADR on disk **ADR-0584**. Version **1.0.328** (pyproject; the wheel and the nine installers rebuilt from this tree). LODESTAR **2.10.1**
(`python lodestar/LODESTAR.pyz --version`). `main` was `d5f9e4a9` (#770) when this was written; its own run was green, 25 of 25. QC-1 / QC-2 / QC-3 bind every session.

## What 2.10.1 did (ADR-0584 is the record)

1. **The date window's note** (both programs, both pages): the tasks outside it are left off the slide and ▦ DATA, and **an exported file still holds them**, names and dates. It used to say that they are left off the PowerPoint and the Excel export.
2. **The Restore box** promises only what comes back: the data date you set, and a marking that a file can raise and never lower.
3. **`LODESTAR.bat`** starts only a Python that runs, and says what to do where none does. It used to hand itself to the Microsoft Store's stand-in.
4. The install guide, the manual (chapters 7, 18, 19 and 25), README and USER-GUIDE say the same. The release kit: `python tools/lodestar/build_kit.py --out DIR`.

## How it was checked

- 22 tests red first on 2.10.0, the old starter on CI's real Windows with its real Store stand-in among them.
- **No slide, date or number changed:** 1,267 cases against `main`, equal in every cell once the two reworded sentences are put back; 43 of 43 exported files equal byte for byte through the real doors.
- The last verifier: Opus 5.6, effort high, blind, because Fable's week was spent (back 2026-12-31 05:00 UTC): `session28/VERIFY-A197-opus.json`. The operator's four-line test: `session28/test-build/TEST-BUILD.md`.

## Open at this writing — read each off the PR, not here

- CI on the close-out head; the operator's test; the squash-merge of #771 by the lead, then `main`'s own run.
- **GitHub's macOS runners** still starve at times ("not acquired by Runner", 0 steps ran). `check` needs that job; one re-run is the operator's standing OK.
- **The operator's MS Project Task Path check** for ADR-0578's item 2: not received.

## NOT done — and where each is recorded

- **2.11.0:** `session23/PART-G-ONEPAGER-REQUESTS.md`, item 4, verbatim. **Parts E and F** (Marco, the .exe): `session22/NEXT-LEAD-PROMPT.md`.
- **Finish variance:** the operator's ruling 16 (2026-12-04), deferred by them on 2026-12-05. A numbers build of its own.
- **Backlog:** ADR-0583 §9, all of it; ADR-0584 (the note of risks outside the window does not say that a file holds them, R-A197-4; Apple's own `python3` stand-in, not looked at); ADR-0582 §9 (V2-7, a very long list); a control character in the slide Title breaks the PowerPoint; the one-block (24 h) calendar
  ruler (ADR-0578 §8); with scripting off, a refused choice's sentence lies under its pane (ADR-0581 §7.9).
- **Old branches:** `claude/upbeat-cori-q5zp6f` after the merge.
- Everything in the archive's top four sections still stands, except what 2.10.0 and 2.10.1 did.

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
