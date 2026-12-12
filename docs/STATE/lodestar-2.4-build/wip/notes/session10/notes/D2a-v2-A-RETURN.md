# D2a second verifier, lens A (the rule and the numbers): RETURN

A = /tmp/claude-0/s/930919576845/scratchpad/build/scratch/D2a-v2/A. Nothing under wt/ or the main checkout was edited.
I tested a tar copy of wt/D2a (A/tree; `diff -rq` against the wt showed only the 12 changed files and 2 new files)
and `git archive cc165f5` (A/base). I made no git worktree.
Import proof, printed by every probe: `IMPORT .../A/tree/src/schedule_forensics/__init__.py` (base runs: `.../A/base/src/...`).
I formed my view before I read the first verifier's and the fixer's returns. Neither return reports defects A or B below.

## VERDICT: FIX-NEEDED. Two defects, both proved, both narrow. The product follows L-15's code literally. The ruling's own code has both holes.

### DEFECT A: `_done_part` raises ZeroDivisionError on a file that cc165f5 reads.
`num = int(...)` and `den = int(...)` truncate fractional seconds, and `_DATETIME_RE` accepts fractions (`\.(\d{1,6})`).
So `finish > start` does not guarantee `den > 0`.
Case: Start 2026-03-03T23:59:59.7, Finish 2026-03-04T00:00:00.2, Stop 2026-03-04T05:00:00, 50 %. That gives den = int(0.5) = 0, days = 1, num = 18000.
Command: `PYTHONPATH=$A/{tree|base}/src python3 -u probes/zerodiv.py $A/{tree|base}`.
- tree: `document RAISED ZeroDivisionError integer division or modulo by zero`
- base: `document OK items 2 [('1', 100.0, 'n/a'), ('2', 50.0, 'n/a')]`
`lodestar_actions` catches only ValueError / Refused around `document()` (lines 590, 737). ZeroDivisionError is an ArithmeticError, so the load fails with an uncaught error.
The HTTP response is UNVERIFIED: I did not drive the route.
Fix: guard `den <= 0`, or compute num and den from exact `timedelta`. The lead must amend L-15.

### DEFECT B: a done part that rounds to 0.0 is drawn, written, and then refused by the program's own restore.
`round(k / days, 6)` is 0.0 when k/days < 5e-7 (k = 1 needs days > 2,000,000).
Case: Build at 50 %, Start 1990-01-01T08:00, Finish 9000-01-01T08:00, Stop 1990-01-02T08:00 (drawn days 2,560,350, k = 1).
Command: `PYTHONPATH=$A/tree/src python3 -u probes/zero_part.py $A/tree`.
- `Build percent 50.0 done_part 0.0`
- `layout: x0 112.0 ... progress_x 112.0 progress 50.0 legend progress True`. That is a zero-width span with the "Shaded" legend entry.
- `record row [..., '2', '0.0']`
- json, pptx, pdf and xlsx all print `Nothing restored from x.<door>: the values of row 3 of the record's list schedule carry a done part that is not a number between 0 and 1.`
- base (same probe): `restore: restored` at every door.
The input is absurd (a 7,000-year bar), but the program refuses an export it wrote itself.
Fix: `part = round(k / days, 6)`, then `None if part <= 0`. The D2a brief item 2 had this `<= 0 -> None` rule and L-15 dropped it.

## 1. The changed src against L-1 and L-15, word for word
- `web/lodestar_schedule.py::_done_part`: the guard, the `>= 100 -> 1.0` path, Stop / start / finish / `finish <= start`, num, den, days, `num <= 0`, the same-day `2*num >= den`, integer half-up k, `k <= 0`, and `k >= days -> 1.0 else round(k/days, 6)` all match L-1.1 and L-15 verbatim. `document()` passes `done_part=_done_part(task)`.
- `reports/onepager.py::shade_part(milestone, percent, done_part, schedule)` matches L-1.2 verbatim. The Timeline passes `bool(it.shape)`. Compare passes `bool(doc.current_derived)`; see section 5.
- Docstrings of `_done_part` and `OnePagerItem.done_part` say what L-1.1 and L-15 ask: summary None at any percent, complete 1.0, Excel None, rounded to whole drawn days.
- `session_payload`: the 12th cell is written only when set. The refusal words are "above 0 and up to 100" (L-1.3 rewording). A 100 % row whose part is not 1.0 gets "no export writes". "wider than twelve cells" is there.
- The L-15 premise "days = item.finish - item.start" holds: `_stored_dates` gives `task.start.date(), task.finish.date()`, and my layout probe built a and b from `it.start` / `it.finish` with 0 BAD.

## 2. Independent raw-XML oracle (A/probes/oracle.py: stdlib ElementTree, Fraction, integer half-up; no product import)
Command: `PYTHONPATH=$A/tree/src python3 -u probes/compare_all.py <all 11 golden *.mspdi.xml.gz>`. Every task, not a sample.
- `Hard_File_updated4_24h ... tasks 142 ... with done part 73 ... mismatches 0 | items 141 items with part 73 item mismatches 0`
- `Large_Test_File2 ... tasks 2125 ... with done part 725 ... k==0 1 ... complete summaries 116 mismatches 0 | items 2124 ... item mismatches 0`
- `Large_Test_File ... tasks 2126 ... with done part 716 ... complete summaries 117 mismatches 0 | items 2125 ... 0`
- `Large_Test_File_Leveled ... tasks 2126 ... with done part 716 ... mismatches 0 | items 2125 ... 0`
- The 7 other golden files: 0 mismatches. `TOTAL MISMATCHES 0`.
Red twins (in-memory mutants, probes/mutants.py):
- `no_L15_raw_fraction`: `TOTAL MISMATCHES 618`
- `summary_shaded_at_100`: `666`
- `trunc_not_halfup`: `10`
- `float_round`: `0`, and `days_from_instants`: `0`. The real files cannot tell these two apart from the product. The builder's tests do: on my copy, float_round gives `1 failed [exact-half-five-days]` and days_from_instants gives `2 failed [late-start-dates-not-instants], [stop-date-is-not-the-share]`.
Instants in all golden files: `fractions 0`, `offsets 0`, some whole nonzero seconds (e.g. LTF2 `nonzero seconds 238`). So L-15's "whole seconds" premise holds on the committed files. It does not hold for every file the reader accepts (defect A).
24 h file: UID 389 (67 %) has share exactly 1.5 of 2 days, so k = 2 and the part is 1.0. The whole bar is shaded at 67 % by L-15's half-up rule.

## 3. Hand edge cases (probes/edges.py, through the product reader; expected values written by hand)
Every case printed OK except the two marked:
- `exact half tie share 0.5 (4d) ... k 1 ... expected 0.25 ... got 0.25`; share 2.5 gives k 3, 0.75 (half-even would give 2); share 1.5 gives k 2, 0.5.
- Same day: Stop 12:00 gives `None`; 12:30 (exactly half) gives `1.0`; 12:29:59 gives `None`.
- k rounds to 0 (share 0.4) gives `None`. k rounds to days (share 9.6) gives `1.0`. Share 9.4 gives `0.9`.
- Stop before Start `None`. Stop == Start `None`. Stop after Finish `k 18 ... 1.0`.
- Seconds: den 172801, num 129600 (share 1.49999) gives `0.5`. den 172800 gives `1.0`.
- Summary 100 % `None`. Summary 40 % with a Stop `None`. Milestone 50 % `None`. percent None, 0 and absent `None`. 100 % with no Stop `1.0`. 150 (the reader clamps it) `1.0`. 99 % with no Stop `None`.
- DST: the reader drops any UTC offset (`_parse_iso`: "An offset is dropped, not applied"). Instants are naive wall-clock, so a DST change cannot reach the share: 2026-03-07..09 with a Stop on the 8th gives `0.5`. With offsets -05:00 / -04:00 written, also `0.5`.
- 128-day bar, k = 1: `0.007812`. That is `round(0.0078125, 6)` rounding half-even on the float. It follows L-15's `round(k/days, 6)` literally.
- MISMATCH (finding): Stop `...20:00:00.9` past a non-integer tie gives `got 0.5`; the exact value is 1.0. This is int() truncation, the ruling's literal code.
- MISMATCH: the sub-second bar gives `RAISED ZeroDivisionError` (defect A). The 7,000-year bar gives `got 0.0` (defect B).

## 4. Where the bar is drawn (public builders; expected x from the layout's own t0, t1, x0, x1 and the oracle's part)
Timeline (probes/layout_tl.py): every item laid out alone, plus 3 windows per in-progress item cutting its left end at 1, n/2 and n-1 days:
- `Hard_File_updated4_24h ... {'ok': 172, 'hidden': 68, 'shown': 104}`
- `Large_Test_File2 ... {'ok': 3720, ...}`, `Large_Test_File ... {'ok': 3711}`, `Leveled ... {'ok': 3711}`. 0 BAD.
- Checked on each: progress_x == drawn x1 by `==` when part >= 1; otherwise clamp(a + part*(b-a)) within 1e-9. progress == min(100, percent). Placed.done_part. The legend entry exactly when a span is drawn.
- Teeth: `no_whole_branch` gives `BAD 47`; `complete_summary_whole` gives `BAD 19` / `104`; `show_by_points_never_hide` gives `BAD 112`.
Compare (probes/layout_cmp.py): the SSI pair in chunks of 4 UIDs (one REMOVED, one ADDED, two MATCHED), plus left-cut windows through `window_compare`:
- `{'hidden ok': 4277, 'no-current ok': 1359, 'shown ok': 1774} legend mismatches 0 matched rows whose PRIOR part differs 290`
- LTF to LTF2: `{'hidden ok': 4231, 'no-current ok': 1222, 'shown ok': 1801} legend mismatches 0 ... differs 394`
- Teeth: expecting PRIOR's part (SWAP=1) gives `shown BAD 217 ... hidden BAD 73 ... legend mismatches 2`. The three mutants give 41 / 397 / 87 BAD.
So only the CURRENT bar is shaded, never PRIOR and never a ghost.

## 5. L-1.2's precondition, POLARIS², and Compare's `schedule`
Producers of OnePagerItem (grep, tree and base alike): `lodestar_schedule.document` (percent and shape both set), `session_payload` line 577 (base item, then `replace(percent=, shape=, ..., done_part=)` at line 513; an empty shape is refused "carry no shape"), the Excel parser `onepager.py:1350` (no percent, no shape), and the risk item `onepager.py:3570` (no percent).
No path gives an item a percent with an empty shape. So `shade_part(schedule=False)` with a percent is unreachable today, and no path shades a complete summary whole. POLARIS²'s `web/onepager.py::_onepager_layout` passes `doc.items` unchanged.
Executable (probes/shape_census.py):
- `excel items 3 shapes {''} percents {None} done_parts {None} derived ''`; `excel layout spans 0 legend progress False done checks 1`
- SSI documents: `empty shape 0 percent None 0 derived 'schedule'`
- `sched->excel current_derived '' == bool(shape of every current item) True`; `excel->sched ... 'schedule' ... True`
- Restored pair: `restored compare current_derived 'schedule' True`
`CompareDoc` is built only at onepager_compare.py:1042 from `current.derived`. `derived` is set only by `document()` and `schedule_from_record()`, and both give every item a shape. So `bool(current_derived)` == `bool(CURRENT's shape)` on every path I found, live and restored.

## 6. The record
- 12 cells, tree (probes/roundtrip25.py): `h24 row widths {11: 68, 12: 73} items with part 73 12th cell == repr(part) on exactly those rows: True`. json, pptx, pdf and xlsx each print `parts equal True doc equal True layout equal True`. LTF2: `{11: 1399, 12: 725}`, same four doors True.
- 2.4.0 writer at cc165f5 (probes/write24.py, `VALUES_WIDTH 11`): 31 records and exports, including the 24 h file, LTF, LTF2, a pair, and percents "150", "-5", "1e3", "NaN", "Infinity", "4.9e-324", "1e-320", "050", "5E1" and "  42 ". Restored by the tree (probes/restore24.py): every line `OK`, `BAD 0`. For example `h24.pptx restored items 141 with done part 0 complete 111 shaded spans+legend 0 OK`.
  So no 2.4.0-written record is refused by the new percent checks. The reader clamps percent to 0..100, and the writer writes `_percent_text`.
  Teeth: the tree-written records under the same probe print `BAD 31`.
- Refusals on a hand-built LTF2 record (row of UID 6997, 52 %, part 0.091163):
  - `percent 150` gives `... carry a percent complete outside 0 to 100`
  - `-0` and `100.0` give `... carry a percent complete no export writes`
  - `abc`, `inf`, `0` and `1.0000001` give `... carry a done part that is not a number between 0 and 1`
  - `0.50`, `1` and `1e-07` give `... carry a done part no export writes`
  - a part on a 0 % row gives `... carry a done part, but no percent complete above 0 and up to 100`
  - 0.5 on a complete row gives `... carry a done part no export writes`
  - a milestone at 50 % or at 100 % gives `... carry a done part on a milestone`
  - a 13th cell gives `a values row of the record's list schedule is wider than twelve cells`
- Findings, by design and not defects: a forged `1.0` on a complete SUMMARY row restores (`RESTORED done_part 1.0 percent 100.0`), because the record cannot tell a summary from a task (L-6). A part such as 0.123457 that is no k/days value restores, because there is no date check (brief item 8).

## Also run
The two new test files on my copy: `130 passed in 7.95s`. I did not run the full regression.
