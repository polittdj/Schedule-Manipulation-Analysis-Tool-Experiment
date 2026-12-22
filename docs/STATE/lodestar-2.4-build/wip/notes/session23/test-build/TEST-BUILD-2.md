# LODESTAR 2.8.1 TEST 2: hand-over for the operator's test (lead A192, 2026-12-22)

**This is the merge gate for 2.8.1**, with the nine lines the operator passed on test 1. `LODESTAR-2.8.1-test2.zip`: `LODESTAR.pyz` (commit `f18470c7` with only its
version line changed), `LODESTAR.bat`, `mpxj/`. It answers `LODESTAR 2.8.1 TEST2 2026-12-22 f18470c`. Sums: `SHA256-test2.txt`.

## What changed since test 1
Only the panes (R-A192-14): Format > Swimlane background colour… and Format > Bar and milestone colour…, each a two-column list with one heading row and its own reset. No painter,
export or record moved (270 exports of 09fe9d01 and of this tree hash the same).

## What to check (PASS or FAIL for each number, and a screenshot of the bottom line of the page)
1. **Version.** The bottom line reads `LODESTAR 2.8.1 TEST2 2026-12-22 f18470c`.
2. **Swimlane background colour…** lists each swimlane once with its background. White and Grey change what is BEHIND the bars and nothing else.
3. **Bar and milestone colour…** lists each swimlane once with its bar colour. It changes the bars, the milestones and the left edge.
4. **Each reset** puts back only its own.
5. **One export** (PowerPoint or PDF) with both used looks like the page.

## Checked by the lead through this exact pyz
Python 3.10.20, `smoke5-test2.py.txt`, 27 of 27, with two real .mpp files.

## Result (the operator)
2026-12-22, the operator, per line: 1 PASS · 2 PASS · 3 PASS · 4 PASS · 5 PASS. The PASS covers the pyz of `f18470c7` (zip sha256 `23a3a8a5…`).
