# ADR-0579 — SSI's all-predecessors export for UID 152 confirms item 2's link slack and lead ruling F1 on an outside tool; the 9 mismatches of the June export are a mispaired fixture and two SSI conventions

**Status:** Accepted · **Date:** 2026-12-20 · **Session:** lead A189 · **Extends:** ADR-0578 (§8 limit 1, §9),
ADR-0554 (its unexplained minute-level residual, block appended there) · **Changes:** tests and fixtures only — no `src/`
change, no version change (1.0.323, LODESTAR 2.7.0)

## 1. Context

After LODESTAR 2.7.0 merged (`027bfdc4`, ADR-0578), the operator sent two SSI Directional Path exports for focus UID 152.
- **The first** (`…2026-12-20-11-13-23.xlsx`) is value-identical to the July export already pinned as
  `tests/fixtures/golden/ssi_uid152` (76 rows, the 0-slack chain). Checked against it, item 2's driving test agrees on 75
  of 75 links. The 76th task, 6997, is the chain's origin and has no driver under one day.
- **The second** (`…2026-12-20-11-16-44.xlsx`, sent twice; both copies have the same SHA-256) is NEW. It has 787 rows:
  every predecessor of 152 with its driving slack, plus 4 successors. It carries `Large_Test_File`'s own stored dates on
  784 of 787 rows.

## 2. What it measured (lead re-ran each figure)

The identity tested: SSI's driving slack of each predecessor P = the least over P's links to a task on the trace of
(that task's SSI slack + item 2's relationship slack of the link).

| Check | Result |
|---|---|
| Identity, item 2 as shipped (F1: successor's leveling delay counted) | **780 / 782** |
| Identity, F1 removed | 779 / 782: 5271 → 5272 (into a task leveled 7 elapsed days) is off by exactly 5.0 working days |
| The 2 left with F1 | 5267 and 5272, the leveled tasks themselves: SSI reads each higher by exactly its own delay (10.0 and 5.0 working days) |

So:
- **F1 is now checked against an outside tool** on the one leveled in-link this trace holds.
- **On links out of a leveled task, SSI places it at its un-delayed dates.** The export shows exactly those dates for
  5267 and 5272. Item 2 deliberately keeps the stored dates there, and is right for the file: the investigator's
  example is LTF_Leveled 5317, whose stored start equals 5316's delayed finish to the second (11:04:42), so "pushed by
  5316" is true. Under SSI's convention that verdict would flip to 'undriven', which is false about the file. Item 2
  does not report the quantity in which SSI's convention differs.

## 3. The June export's 9 mismatches — root causes (investigator, Opus; lead re-ran the red check)

1. **Mispaired fixture.**
   - The 2026-06-23 export matches `ssi_uid152_leveled` on only 753/783 rows. The 30 that differ are a resource-leveling
     chain (5265–5275, 5333, 5336–5344, 6471–6480) that was re-leveled between saves: a third version no fixture holds.
   - With the export's own dates substituted, the identity is **782/782** against either golden. The 7 large mismatches
     (up to 46 days) sit in or one link above that chain.
   - The fixture's own `_source` already cites the right export (2026-07-14).
2. **Seconds.**
   - The leveled file stores sub-minute times (16:02:24 …). `schedule_slack._Ruler.offset` rounds to the nearest
     minute; SSI floors the fractional minutes.
   - On the version-matched 2026-07-14 export, flooring gives **782/782**; our rounding leaves exactly {4618, 4620, 5267,
     5268} at one working minute; a ceiling mutant gives 777/782.
   - This is the likely cause of ADR-0554's unexplained minute-level residual (Leveled 4616/4620, 151.66 vs 151.65).
     That is **UNVERIFIED on the engine's own value**: only item 2's replica arithmetic was measured.
   - It changes no item-2 verdict on any tracked pair: the floor variant was run through `schedule_push.pushes` on all
     six pinned pairs.
3. **SSI's "Ignore leveling delay" option** was ON for the July run (its screenshot in the intake; ADR-0251).
   - That run keeps 5269's 166-minute delay as slack on 5267 → 5269; F1 removes it.
   - With F1 off and flooring, the July export is 782/782.

Red check: `scratchpad/uid152/inv/redcheck.py` asserts every root cause by its exact mismatch set. It passes, and its
ceiling mutant fails (lead re-ran both). It is not committed; the scratch tree is the evidence store, as in ADR-0577.

## 4. Decision

- **Pin the new export** as `tests/fixtures/golden/ssi_uid152_allpreds/case.json`: the five columns verbatim, task names
  omitted, the source file's SHA-256 recorded. The .xlsx itself is not committed (the CUI guard blocks it).
- **Add `tests/reports/test_schedule_push_ssi152.py`** (3 tests):
  - the pairing (784/787, the off set exactly {5267, 5272, 7015});
  - the identity (782 links; mismatches exactly the two leveled tasks, by exactly their own delay);
  - F1's teeth (5271 exact with the delay, +5.0 days without).

  Red first: with `schedule_push._delay` mutated to return no delay, two tests fail by name.
- **No `src/` change.** The rounding difference is an SSI convention below one working minute that flips no verdict.
  The engine-wide question belongs with ADR-0554's residual, not item 2.

## 5. Still UNVERIFIED (ADR-0578 §9 narrowed)

- **"Moved since PRIOR"**, the other half of item 2's rule, still has no external oracle: every SSI export is
  single-file.
- **F1 is externally checked on one leveled in-link only.** No tracked export traces a slipped leveled task across two
  versions. An SSI export on Hard_File_updated focused on UID 178 would.
- **ADR-0554's engine residual** as the same floor-versus-round cause.
