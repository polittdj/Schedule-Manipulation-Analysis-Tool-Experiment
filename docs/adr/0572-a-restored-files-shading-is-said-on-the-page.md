# ADR-0572 — A slide restored from a file says that its shading comes from the file: LODESTAR cannot tell from a restored record where a task's work stopped (lane RS, LAW 2)

**Status:** Accepted · **Date:** 2026-12-18 · **Extends:** ADR-0544 (every export restores its slide); ADR-0573 (lane
CONV) — this is R-139 Q6, "the restore route", built after CONV · **Part of:** ADR-0575 (LODESTAR 2.5.0, the unit) ·
**Rulings:** R-139 Q6, R-160, R-161, R-162, R-167 · **Version:** LODESTAR 2.5.0 (`lodestar/LODESTAR.pyz` of the frozen
head 419c1e0, sha256 `4f34c4f2…cf1b`) · package: the version stage F's close-out sets above `main`'s (`main` reads
1.0.320 on 2026-12-18)

> Rulings as ADR-0569's note says; the lane's notes and RETURNs are `session17/notes/RS-*.md` and its brief
> `session17/lanes/RS.md`. The lane is commit 2a9e2f7. Tree facts marked "(tree)" checked against 419c1e0.

## Context

C' (ADR-0575, "Lane C'") unshades a bar whose recorded work stops before its done point, by READING the schedule's work
records. A record (the PowerPoint / PDF / Excel export's slide data) carries the drawn done parts but no build identity
(R-131): a record written before C', or by a build that converted with a converter writing no work records (lane CONV's
hole, ADR-0573), restores its done parts as written and shades bars across a stop with no word. The operator was told to
discard decks made by the 2026-12-11 TEST build (R-139 Q6) and said "yes" to building the route now (R-160).

## Decision (R-160's shape, as built — web/lodestar_studio.py +40)

- `RESTORED_SHADING` (one source; tree: lodestar_studio.py :445-449): "The shading on these bars comes from the file you
  restored, not from reading the schedule: LODESTAR cannot tell from a restored file whether work stopped before the Stop
  date. Load the .mpp to have it checked."
- `restored_shading(doc)` = no schedule held AND no digest AND a done part. `_restored_notices` reads the DRAWN document
  only (`page_model`); notice title "Shading from a restored file" (tree :477).
- Every door: the JSON record, the workbook form route (scripted and with JavaScript off), the PPTX and PDF carriers,
  Compare's two slots. PAGE-ONLY: never in an export, the record, `doc.notes` or the page's JSON block; no change to the
  record format; a page holding the schedule itself never shows it; reading the .mpp again removes it.
- **Compare follows the DRAWN document** (R-161): Compare draws only CURRENT's done parts, so a restored PRIOR shows the
  sentence once Swap makes it the drawn one — showing it for an undrawn prior would be a false sentence.

## What was measured (figures as the rulings print them)

| Agent | Model | What |
| --- | --- | --- |
| RS-B (builder) | Opus | built; Compare's reading (the drawn document) put to the lead (R-161) |
| RS-V1 (first verifier) | **Opus** (Fable spent until 2026-12-17 05:00Z: ADR-0564's Fable verifier NOT met) | the built archive, python3.10 -I, real HTTP: records from pre-C' (f258dcdc) and the real July class (42d92dc9) with real Java: 9 shaded bars; 72 restores (3 records x 2 pages x 3 carriers x 2 routes x scripted / no-script): the sentence once on the landed page, never on the other, shading kept; head archive 0 of 72; a reload keeps it; reading the .mpp removes it; undo / redo / Swap hold; a release past MAX_HELD never shows it; own leak scan clean; four views; 0 PRODUCT / 0 TEXT; TEETH-1 (V6), TEETH-2 (V7 / V11) (R-161) |
| RS-FIX1 / RS-RV1 | Sonnet / Opus | tests only; RS-RV1 PASS: 26 of 26 mutants red by name (R-162) |
| Lead (carry-in 2a9e2f7) | — | src diff read whole; LODESTAR.pyz 1,952,457 B, 59 members; restored_shading 57, pyz 36, installers 75, state_docs 5, precommit 179, stopped_tasks 22, py310 11; ruff / format / mypy (195) / bandit clean (R-162); CI #2258 on 35bb85e every context green (R-167) |
| DELIVERY-PROBE (the hand-over zip) | not recorded | six exports of the frozen archive restored into fresh processes on Python 3.10: each landed on its own page with the export's title, takeaway and data date (§6); the restored-shading notice itself is not quoted in its return (not asserted here) |

## What fell (QC-3)

- **The second verifier owed on a LAW 2 lane did not run.** RS ran ONE verifier (RS-V1) and one re-verify (RS-RV1), both
  Opus (Fable spent). Said here in words; UNVERIFIED by a Fable verifier.
- "Show the sentence for any restored slot on Compare" FELL by reading (R-161): it would be false for an undrawn PRIOR.

## DISCLOSED LIMITS

1. The sentence cannot say WHETHER the shading is wrong — only that LODESTAR cannot tell; loading the .mpp settles it.
2. RS-V1: the notice sits below the first screen at 1440 x 1100 (RS-3, the operator's call).
3. RS-V1: the notice stays while a date window hides every shaded bar (RS-4, the operator's call).
4. A record carries no build identity (R-131): nothing in an export says which LODESTAR, or which converter, drew it.

## Default words, the operator's to change

`RESTORED_SHADING` (above) and its title "Shading from a restored file" (R-160: "default words, the operator's to change
at close-out").

## POLARIS behaviour changes

None: `web/lodestar_studio.py` is LODESTAR's (page_model only).

## Consequences

- Stage E backlog: `session20/stageF/STAGE-E-BACKLOG.md` RS-1 … RS-4 (R-162 N1 / N2, RS-V1's two notes).

## UNVERIFIED

- A Fable verifier's reading of this lane (above). Windows; the operator's own restored decks.
