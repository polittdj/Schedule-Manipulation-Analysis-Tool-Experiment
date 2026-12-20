# Handoff — 2026-12-19 (LODESTAR 2.6.0, build 1 of 3, on PR #762: the operator's quick fixes — change log named once and start first, 9-pt marking, Bright default, the latest status date, a typed data date, uniform swimlanes, Unique ID + Schedule columns · CI split into shards (#761, merged) · ADR-0576, ADR-0577 · v1.0.322)

> **Next-session card (lead A187's choice; the operator left model, effort and boundaries to the lead):** build 2 of 3
> (numbers and data: request items **2** driving predecessor UID(s) of each slipped task, **9** a Timeline from several
> schedules with (file, UID) identity, **10** "Add a field" → Excel only) is NUMBERS / engine work → model **Fable 5.2**,
> effort **high**, **START IN PLAN MODE**. Start it only AFTER the weekly reset: `get_session`'s `rate_limit_info` said
> resetsAt **2026-12-24 05:00Z** on 2026-12-18; that Fable resets at the same moment is UNVERIFIED (the operator reads
> their own usage page). If it must start sooner: Opus 5.5 high leads and Fable is kept for its one verifier.
> Efficiency rules (2026-12-18) stand: a labelled TEST build early; ONE verifier with a known-issues list and a stopping
> rule; read `list_sessions` / `get_session` before re-running a predecessor's work. CI now takes ~42 min (ADR-0576).

> Written by lead A187 on `claude/lodestar-2-6-build1-17976450749403` (PR #762). CI's result, the merge and the
> operator's test are read off the pull request and its conversation, never off this file.

STATUS (current) — Highest ADR on disk **ADR-0577**. Version **1.0.322** (pyproject; the wheel and the nine installers
rebuilt from this tree with `SF_MPXJ_REF=163d1942030851cae63bbf6cb50e8ed37795bb5a`). LODESTAR **2.6.0**
(`python lodestar/LODESTAR.pyz --version`). `main` was `eefc4d65` (#761) when this was written. QC-1 / QC-2 / QC-3 bind
every session.

## What build 1 did (ADR-0577 is the record)

1. **Change summary (item 1):** start delta before finish everywhere (box, Excel "Change log", DATA drawer, both JS
   tooltips); the worst-slip task is named ONCE (`worst slip: <its line>`); a box with one changed task has no
   "worst slip". `reports/onepager_compare.py` `row_changes` / `_summary_box`.
2. **CUI marking 9 pt (item 3, LAW 1):** one constant `pptx.MARKING_PT = 9`, both writers, every slide / page; the
   bottom strip 1 pt up so its word box stays on the page. The layout did NOT move (probe 3: a shift cost 34 failures
   and a row of capacity). A render test proves the marking is SEEN on every page (verifier F2), run in CI's
   `print-marking` job with poppler installed (floor 485 → 496).
3. **Bright default (item 4):** `lodestar_view.js`, `lodestar_shell.py`, `lodestar_launch.py`; a saved choice still wins.
4. **Latest status date (item 5):** Compare's data date = the later of the two files' status dates; a Compare export
   records EACH slot's own status date (ADR-0571 limit 1 lifted for 2.6 exports); either slot unrecorded (a 2.5 export)
   → 2.5's rule exactly. Typed exports still record none.
5. **Typed data date (item 6):** commits once, on Enter or leaving the box (was: 6 requests, ended 2026-05-18); a typed
   year before 1000 is refused by name when no loaded document holds a date before year 1000 (verifier
   F1; CI caught that a blanket rule blocked the slider on an early-year list).
6. **Uniform swimlanes (item 7):** the preview's year shading stops at the first lane (as the PDF / PPTX already did).
7. **Unique ID + Schedule (item 13):** appended columns ("Schedule" = the FILE name; "Prior / Current schedule" on
   Compare; an empty "Unique ID" on an ID-less Timeline list) on the Excel sheets and the DATA drawer; old letters kept.
8. **CI split (#761, ADR-0576, merged `eefc4d65`):** 6 + 3 shards, ~3 h → ~42 min, counts identical (12,156 = 12,130 +
   26 new), coverage 96.58 % vs 96.56 %.

## How it was checked

Six premises probed on the pristine tree first (one CHANGED: the layout shift). Three Opus builders in worktrees, one
integrator (re-pinned the byte pins ONCE on the merged tree; class diff 2,963 export pairs, 0 unclassified), one Opus
verifier (F1 PRODUCT, F2 TEETH, both fixed red-first; re-verify on `ee9cec03`), the CI wiring of the visible-marking test.
Fable was at 91 % of its week (operator, 2026-12-18): build 1 ran entirely on Opus — a recorded deviation from
ADR-0564's first-verifier rule (ADR-0577 says why).

## Open at this writing — read each off the PR, not here

- **RECORDED 2026-12-20 (next lead, build 2):** the operator reported **PASS** on `LODESTAR-2.6.0-test1.zip` (their
  word, 2026-12-20, in the build-2 session's opening message; it is not on the PR). PR #762 was **squash-merged as
  `da131f94`** at 2026-12-20 01:46:46Z from head `5dabed1b` (read off the GitHub REST API). Scope of that PASS: the
  test1 pyz is the tree at `c04c3a4e`, BEFORE the F1 fix (a typed year before 1000) and the CI wiring, so the F1 fix
  reached `main` without an operator test of its own; CI's run is the only witness for it. Build 2's first test build
  carries it.

## Known issues of 2.6.0 (disclosed; README "Limits of 2.6", ADR-0577)

1. The DATA drawer shows Unique ID only when the file has IDs; Excel always has the column.
2. A two-line footer of two 255-character file names sits 0.25 pt from the bottom marking (no overlap); a three-line
   footer of >255-character words overlaps (as at 6 pt on 2.5).
3. Preview: the 2-pt gaps between lanes show the background; grid lines cross the lanes.
4. POLARIS² page tables, the per-swimlane summary sheet, risks and logic-links sheets carry no Schedule column.
5. With both slots' recorded dates out of range, the refusal names a carrier-dependent slot (pinned, true either way).
6. PPTX speaker-notes pages carry no marking (as on 2.5); the restore sentence orders the two files by carrier.
7. Not tried on Windows Edge / Chrome or real PowerPoint (headless Chromium, LibreOffice / Carlito only).

## NOT done — and where each is recorded

- **Builds 2 and 3** — `docs/STATE/lodestar-2.4-build/wip/notes/session20/NEXT-BUILD-REQUEST.md` (items 2, 9, 10;
  8, 11, 12) and the operator's answers there. Build 2 also owes REVIEW-B N2 (an in-progress task with no Stop date is
  drawn unshaded and the page says nothing) and the 2.5.0 known issue 2 (a list year 0002-0099 read as 20yy).
- **`check` is skipped (counts as passing) when a job it needs fails** — recorded in ADR-0568 / ADR-0576, unchanged.
- Everything in the archive's top section (2.5.0's NOT-done list: the POLARIS queue #748 / #750 – #753, the critical-path
  audit awaiting "GO", the branch housekeeping audit, the build working files) still stands.

# (prior) handoffs — archived

> The earlier handoff sections now live in **[HANDOFF-ARCHIVE.md](HANDOFF-ARCHIVE.md)** (newest-first,
> verbatim), and the full append-only per-session history is in **[SESSION-LOG.md](SESSION-LOG.md)**.
> Per ADR-0246 this file keeps ONLY the current STATUS section above, so the entire live handoff is
> small enough to read in full in one pass every session (and the SessionStart hook auto-injects it). When you
> write the next handoff, MOVE the current section to the top of `HANDOFF-ARCHIVE.md` (demote its
> heading to `(prior) Handoff`) and REPLACE the section above — do not stack another archived heading
> here. This single pointer is intentionally the only such heading in the file; the size guard enforces
> that.
