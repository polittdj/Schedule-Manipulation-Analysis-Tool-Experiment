# LODESTAR 2.9.0 TEST 1: hand-over for the operator's test (lead A193, 2026-12-24)

**This is the merge gate for 2.9.0.** `LODESTAR-2.9.0-test1.zip` holds `LODESTAR.pyz` (commit `47828691` with only its version line changed: 62 members, one
line differs), `LODESTAR.bat` and `mpxj/` (keep it beside `LODESTAR.pyz`). It answers `LODESTAR 2.9.0 TEST1 2026-12-24 4782869`. Sums: `SHA256-test1.txt`.

## What to check (PASS or FAIL for each number, and a screenshot of the bottom line of the page)
Start on the Timeline with your Large Test File .mpp. Swimlane field: Text4. Include flag: Flag13.
1. **Version.** Look at the bottom line of the page. It reads `LODESTAR 2.9.0 TEST1 2026-12-24 4782869`.
2. **Waterfall.** Look at the slide from top to bottom. Each task has a row of its own, and the tasks that finish first are at the top. (A summary bar is
   the one exception: see 3.)
3. **Summary bars.** Find your three summary bars. Each one is just above its own tasks, even when it finishes later than they do.
4. **Split bars.** Put the slide beside MS Project and look at tasks 6997, 5541, 5540 and 5543 (View > DATA table shows which name has which Unique ID). Each
   bar is broken in the same places as in MS Project, with a dotted line across each stop.
5. **A long list.** Data > Excel columns… : choose Swimlane field "Event (Text29)" and Include flag "Honeycutt (Flag3)". Now two tasks may
   share a row, and each half still runs from the earliest finish down to the latest.
6. **The line.** On that same slide, Format > Swimlane background colour… : make one swimlane White and another Grey. A thin dark grey line is easy to see
   between every two swimlanes: White, Grey and tinted.
7. **Compare.** Open Compare and load a PRIOR and a CURRENT .mpp. The same line is between the swimlanes, and it runs on across CHANGE SUMMARY.
8. **PowerPoint.** Go back to the Timeline with Text4 and Flag13. File > Export PowerPoint, and open it in PowerPoint. The order, the split bars and the
   dotted lines look the same as on the page.
9. **Restore.** File > Clear, then File > Restore a slide… and pick that PowerPoint. The same slide comes back, split bars too.
10. **The marking.** Click "Mark Unclassified", then File > Export PDF. Every page of the PDF has the green Unclassified strip at the top and the bottom.
    (Click "Mark CUI" when you are done.)

## Known in this test (disclosed)
- A list can take more slides, or smaller type, than in 2.8.1: one task a row needs more room.
- 2.8.1 refuses a slide with a split task (record format 8), by name. An older export opens in 2.9.0 in the new order, but it cannot show stops: load the .mpp.
- A Compare exported by this build, with a stop in CURRENT and none in PRIOR, says after a restore that the file "may not say where work stopped". That file does say
  it. Nothing is drawn wrong (V3-1, the lead's ruling is open).
- Compare with a date window may name a task whose work could not be read as "this bar" when its bar is outside the window (V3-5).
- Compare compares dates: a task whose stops changed while its dates did not reads "unchanged".
- In check 5, "Event" and "Honeycutt" are the names in the project's copy of the file. If yours has no such names, any flag with about 70 tasks will do.

## Checked by the lead's packager through this exact pyz
Unzipped clean, Python 3.10.20: `smoke6.py.txt`, 69 of 69, through its own .mpp intake: `Large_Test_File.mpp` (2,125 items on 36 slides, its 27 split tasks held to
MPXJ's dates and these four to the MS Project screen), then Compare with `Hard_File.mpp` and `Hard_File_updated.mpp`; every export, every restore into an empty page, both
markings. Your 18 tasks were run from that file's XML with Text4 and Flag13 added, because the project's copy does not hold those two fields. The same script on the
2.8.1 test build fails 15 lines, the new ones. Both pages opened in Chromium, Bright view, with no script error. Not tried: Windows, Edge, real PowerPoint, print, the dark views.

## Result (the operator)
2026-12-24 01:38Z, the operator, verbatim: "all 10 Pass". The screenshot followed in the same session: the page's bottom line reads
`LODESTAR 2.9.0 TEST1 2026-12-24 4782869` on the operator's own computer (Bright view, CUI marking on). **The merge gate for test 1 is met: 10 of 10, for the program of 47828691.** Any later change to `src/` beyond the
version line needs a short test 2.
