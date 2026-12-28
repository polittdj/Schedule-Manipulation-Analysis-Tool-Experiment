# The stress test of 2026-12-27: every metric attacked

The operator: "do a rigorous stress test. And try to break every one of the metrics." Two independent testers and the lead, on v1.0.329's tree. The DCMA-14 half is in ADR-0585 and is fixed. **S1, S2, S3, S4, S5, S6, S7, S8, S9, S10 are fixed (each row names its ADR); the rest is open on `main`.** Each item is a claim to re-run on the current tree before any code changes (QC-1); one class per pull request.

`stressB-defects.py.txt` prints D1 to D18. `lead-*.py.txt` are the lead's own cases. Copy them out of this folder with a `.py` name; the lead's cases read `/tmp` paths of that session for the Hard_File `.mpp` conversions.

## What held

No exception, NaN or infinity on 9,955 random schedules and 30 fixtures. Reorder, date shift, rename, renumber and cost × 10: 0 violations on 2,593 pairs. 27 metric ids equal to an independent implementation on 2,491 pairs. Driving slack equal to brute force on 3,717 checks. The 15 manipulation finding types: 30 of 30 must-fire / must-not pairs. No defect found in CEI, HMI, FEI / BRI, change metrics, float bands, float ratio, constraint health, schedule card, WBS breakdown, vertical integration.

## Open, worst first

"Lead" = reproduced by the lead with a case of their own. "Tester" = one party, its script only.

| # | What an analyst would be told | Where | By |
|---|---|---|---|
| **S1 — fixed, ADR-0586** | /integrity: a duration cut on a crew-driven activity has "no effect" (36 of 36 on two Hard_Files, up to 5 days) | `engine/change_effects.py` `_with_task_field`; the started half is A0923-CPM-010 | Lead |
| **S2 — fixed, ADR-0587** | TCPI -1.21 PASS where the budget is already overspent (the 24-hour Hard_File, on a page) | `metrics/evm.py`, `tcpi_denom` | Lead + tester |
| **S3 — fixed, ADR-0588** | SPI(t) 0.25 FAIL turns 1.00 PASS when three finished, never baselined activities are added | `metrics/evm.py::earned_schedule` | Lead + tester |
| **S4 — fixed, ADR-0589** | A 20-day margin, 90 % used, still counts as 20 days, total and effective | `metrics/margin.py` | Lead + tester |
| **S5 — fixed, ADR-0590** | Work due later this month counts as missed: Hard_File_updated 45 past-due finishes where 10 are due by the data date | `metrics/performance_summary.py` | Lead + tester |
| **S6 — fixed, ADR-0591** | HIGH "deleted" for a critical activity that only gained a child; its UID is still in the file | `engine/diff.py` | Lead + tester |
| **S7 — fixed, ADR-0592** | "Calendar gained working time" for 5×8 → 4×10, for a week that LOST hours, for a holiday moved a day | `engine/manipulation.py::_calendar_loosening` | Lead + tester |
| **S8 — fixed, ADR-0593** | No finding at all when a deadline or an FNLT is removed, percent complete falls from 90 to 10, or 3 working days become 1 elapsed day | `engine/diff.py` | Lead + tester |
| **S9 — fixed, ADR-0595** | No finding for a task moved to a 24 × 7 calendar, a leveling delay removed, a budget × 10, a link into a summary deleted | `engine/diff.py` | Tester |
| **S10 — fixed, ADR-0594** | "Redundant" for a lagged link that drives the finish | `metrics/logic_integrity.py` | Lead + tester |
| S11 | A harmless FNLT accused of "holding the date"; an exactly honoured lead called out of sequence; inactive work in the to-go census; PASS on an empty population; staleness 600 %; a renamed resource read as a booking edit | see the tester's script | Tester |

Not tested: booking-level cost and work records beyond the fixtures; driving slack by brute force on several calendars; month-bucketed outputs under a date shift; ALAP (the engine refuses it). No verdict here was checked in Fuse.
