# Handoff — 2026-12-27 (b) (POLARIS: the DCMA link checks, CPLI and BEI count as Acumen does; the critical path test cannot pass when nothing moved · ADR-0585 · v1.0.329)

> **Next-session card (the operator's asks of 2026-12-27, in the order this session recommends):** the defects of `docs/STATE/stress-2026-12-27/README.md`, S1 first, one pull request each; then POLARIS as separate modules, then the One-Pager swap → model **Opus 5.6**, effort **extra high**,
> **START IN PLAN MODE** for the modules and the swap. LODESTAR 2.11.0 stays queued (`docs/STATE/lodestar-2.4-build/wip/notes/session28/NEXT-LEAD-PROMPT.md`); do not run it beside the One-Pager swap: both change LODESTAR.

> Written on `claude/pensive-curie-rec7ub`; the pull request is found by that branch name. CI's result and the merge are read off the pull request, never off this file.

STATUS (current) — Highest ADR on disk **ADR-0585**. Version **1.0.329** (pyproject; the wheel and the nine installers rebuilt from this tree). LODESTAR **2.10.1**, unchanged. `main` was `58cb2a6e` (#771, merged 2026-12-27 04:54Z, tree equal to its green head) when this was written;
its own CI run 52059387696 was still in progress, with no job failed. QC-1 / QC-2 / QC-3 bind every session.

## What this session did (ADR-0585 is the record)

1. Compared all 14 DCMA checks with every whole-schedule Fuse ribbon among the operator's exports: 30 schedules. Checks 1 and 5 to 11 were right.
2. **Fixed, in Acumen parity mode:** Leads, Lags, SS/FF and SF count links over the links into baselined, incomplete work; CPLI reads float in each activity's own day; BEI reads the baseline-duration field; no baseline reads N/A.
3. **Fixed, in both modes:** DCMA-12 delays the activity through the solver's own override; a test in which nothing moved is never a PASS, nor is an open end left by cut logic.
4. The formula audit no longer says that the library lacks these tiles.

## The operator's other asks of 2026-12-27

- **"Double check all metrics … try to break every one of the metrics."** Attacked on 2026-12-27 by two independent testers: DCMA-14 is fixed; **eleven open items are in `docs/STATE/stress-2026-12-27/README.md`** (S1 to S8 and S10 reproduced by the lead, S9 and S11 by a tester alone). The audit's metrics lane (WP-MET) never ran, and its 106 open defect classes (71 repair units) were not re-run here.
- **"I want you to do separate modules."** One codebase, clean modules, separate front ends, as LODESTAR has. A pull request of its own.
  Measured on this tree: `engine/` and `model/` import nothing of `web/`; the tangle is `web/app.py`, 9,487 lines holding 160 routes (43 exports, 35 `/api`, 17 SRA, 15 One-Pager). Cut the ROUTES out by family, one pull request each; the page bodies already moved (ADR-0390).
  Two to read first: `web/__init__.py` imports the whole app (so importing any `web` module loads all of it), and `engine/msp_filters.py` and `engine/msp_field_resolver.py` import `importers`.
- **"Replace the one pager portion of Polaris with the Lodestar", with LODESTAR still a program of its own.** One source that POLARIS pulls in. Read, not built: both programs already run the same `reports/onepager*` and `web/onepager*` modules, and `LODESTAR.pyz` is built from `src/`;
  what POLARIS lacks is LODESTAR's studio (`web/lodestar_*.py`), whose routes live in `lodestar/server.py`. The two sessions each hold a CUI marking of their own: they must share one (LAW 1).
- **The dry-run report** (the operator's PDF, 2026-12-27: 200 made-up pairs, 93 of 99 hidden slips caught, 74 of 101 honest updates flagged). Confirmed in the code: `engine/manipulation.py` never reads remaining duration or a task's notes, and rates every baseline change HIGH. Its four proposals are not built. It says itself that its rates may not be quoted.
  Checked here with cases of our own: every claim that can be run without its 200 files held, and its totals and intervals add up. Its first proposal (flag only where there was a slip to hide) lets a two-step move through: a 10-day cut in a month on track, then a 10-day slip the month after; neither month is flagged. Use it to rank, not to filter.
- **NEW, first in line (T1):** `engine/change_effects.py` restores a changed duration by rewriting the field, the mistake DCMA-12 had. On a crew-driven activity the revert moves nothing, so /integrity calls the cut "no effect": 36 of 36 unstarted crew-driven activities of Hard_File and Hard_File_updated, cut by half, up to 5 working days. The started half of it is A0923-CPM-010 (U32); the crew half was in no record. `engine/path_counterfactual.py` was not tried.

## NOT done — and where each is recorded

- ADR-0585's last section: a Primavera file reads N/A or 0.00 in parity mode, the default, and the page does not say why; three files on which DCMA-12 differs from Fuse, each explained; "2. Leads" and links that touch a summary, UNVERIFIED.
- Five POLARIS pull requests open since 2026-12-04/05: #748, #750, #751, #752, #753. Each has to merge `main` first.
- **LODESTAR:** 2.11.0 `session23/PART-G-ONEPAGER-REQUESTS.md`, item 4; Marco and the .exe `session22/NEXT-LEAD-PROMPT.md`; finish variance (ruling 16); the backlog in ADR-0584, ADR-0583 §9 and ADR-0582 §9.
- Everything in the archive's top five sections still stands, except what 2.10.0, 2.10.1 and this session did.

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
