# D2c-fix-r2v RETURN — FIXED (test-only; src untouched). $B/wt/D2c @ e3c2e81

RE-RUN FIRST (`scratch/D2c-fix-r2v/probes/mut.py`): L14, L13, N3 and L10 each printed `162 passed`, and so did my twins N3p (the PDF's `px < x1 - 0.5`) and L10p (the deck's legend part stroked). All three defects are real.

BUILT (`tests/reports/test_onepager_progress_exports.py` only):
- Defects 1 and 3, in the legend test:
  - Deck: the box is a roundRect; the part's line is `noFill`, read by a new `_outline` reader.
  - PDF: the box's verbs are `m l c l c l c l c h f`, and its moveto is at x + 0.83335 (r = 5 × 0.16667, worked by hand). The part has no `RG`, and its path and operator equal the box's (`f`).
- Defect 2: a real layout fixture `LONG`. It runs from 2020-01-01 to 2026-03-27 at 99 %, with Stop 3/26 17:00. By hand: 2277 days; num 196678800 and den 196765200 seconds; 2276.0002, so k = 2276 and the part is 0.999561. The printed gap x1 − progress_x is 0.36445 pt. LONG runs in the span, mark and PDF-restroke tests.

RED/GREEN:
- HEAD src: `155 failed, 12 passed`.
- Mutants, each red by name:

| Mutant | Failing tests |
|---|---|
| L14 | legend[pptx-TL\|CMP\|SLK] |
| L13 | legend[pdf-*] |
| N3 | mark[pptx-LONG] |
| N3p | mark[pdf-LONG], restroke[LONG] |
| L10 | legend[pdf-*] |
| L10p | legend[pptx-*] |

- Build: `167 passed in 8.76s`.

GATE: tripwire `22 passed`; ruff and format clean; mypy "no issues found in 195"; bandit exit 0. No pin moved.

REBUILD NEEDED: yes, for D2c's src, as before. This round changed only a test.

NUMBERS for stage E: 0.83335 and k 2276 / 0.999561.

UNVERIFIED: none new.
