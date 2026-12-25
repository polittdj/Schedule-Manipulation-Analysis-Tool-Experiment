# LODESTAR 2.10.0 TEST 1: hand-over for the operator's test (lead A195, 2026-12-25)

**This is the merge gate for 2.10.0.** `LODESTAR-2.10.0-test1.zip` holds `LODESTAR.pyz` (commit `bc98710` with only its version line changed), `LODESTAR.bat` and `mpxj/`
(keep it beside `LODESTAR.pyz`). It answers `LODESTAR 2.10.0 TEST1 2026-12-24 bc98710`. Sums: `SHA256-test1.txt`.

## What to check (PASS or FAIL for each number, and a screenshot of the bottom line of the page)
Start on the Timeline with your Large Test File .mpp. Swimlane field: Text4. Include flag: Flag13. Do the lines in order: each one starts where the last one stopped.
A box covers part of the slide. Close it with the × in its corner to see the whole slide.
1. **Version.** Look at the bottom line of the page. It reads `LODESTAR 2.10.0 TEST1 2026-12-24 bc98710`.
2. **Three rows, fiscal years.** Format > Timescale… : set Middle row to "Quarters: Q1". Then set Years run to "October to September (fiscal years)". Above the swimlanes you see three rows:
   FY2024 and FY2025 on top, Q4, Q1, Q2, Q3, Q4 under them, and the months at the bottom. FY2025 and its Q1 both start at October.
3. **How a row is written.** In the same box set Bottom row to "Months: January". The months are written whole. Now set it to "Months: J". Each month is one letter. No bar moves.
4. **A row that does not fit.** Set Bottom row to "Days: 4". The bottom row goes away, and the box says why under the list: "Days are not shown. This slide covers 13 months. Days written “1/4” fit up to 44 days. Months fit."
5. **Days.** Format > Date window… : From 01/15/2025, To 04/15/2025, click "Apply dates". Then Format > Timescale… : set Middle row to "Weeks: Jan 3" FIRST, and then Top row to "Months: January".
   You see months over weeks over days, with a number for every day. Look at a bar that finishes 3/3/25: it ends at the 3 of March.
6. **% complete.** Put the slide beside MS Project and show its "% Complete" column. Each bar that is started and not finished has the same number after its name, summary bars too. A bar at 0 % has no number, and nor has a finished one.
7. **Hide and show.** Format > "Hide % complete": the numbers and the dark shading go away. Format > "Show % complete": both come back.
8. **PowerPoint.** File > Export PowerPoint, and open it in PowerPoint. The three rows, the bars and the numbers are the same as on the page. No word is cut off or lies over another.
9. **Restore.** File > Clear: the slide is gone. Then File > Restore a slide… > "Choose a file", and pick that PowerPoint. The same slide comes back: rows, dates and numbers.
10. **Compare and the marking.** Open Compare, choose a PRIOR and a CURRENT .mpp, and choose Text4 and Flag13 for both. It starts with its own usual rows (years over months), not the Timeline's.
    Set its rows as in line 2. Then click "Mark Unclassified", and File > Export PDF. The words "Unclassified • no CUI controls asserted" are at the top and the bottom of every page. (Click "Mark CUI" when you are done.)

## Known in this test (disclosed)
- **The longest unit always goes on top, so the lists can change places.** In line 5, if you set Top row to Months first, the box moves Quarters up and Months into the Middle row. If you then set Middle row to Weeks, Months are gone.
  That is why line 5 says Middle row first. If you get lost: "Back to the usual timeline", then set Bottom row to "Days: 4", Middle row to "Weeks: Jan 3" and Top row to "Months: January", in that order.
- The same unit in two rows is refused, and the box says "Nothing changed."
- The small message at the bottom right names the rows you chose, also one that does not fit (line 4: "years, quarters, days"). The box is right.
- Three rows are in small type (6 points), so that no bar has to move.
- The dark shading and the number are two different things: the shading ends at the task's Stop date. A summary bar has a number and no shading.
- The number takes room. A crowded slide can come out in smaller type; "Hide % complete" gives the larger type back.
- A short piece of a year at the edge of a long slide can be without a name, and then its quarter has none either.
- In the PowerPoint and the PDF the lines of the timeline stop at the swimlanes, and the marking is in purple letters for both markings. On the page the Unclassified strip is green.
- LODESTAR 2.9.0 cannot open a slide with rows of its own, or with the % complete hidden. It says so by name.
- If your copy of the file is not from the same day as the project's, the years, the length in line 4 and the bars of line 5 can be a little different.

## Checked by the lead's packager through this exact pyz
Unzipped clean, Python 3.10.20: `smoke10.py.txt`, 159 of 159, through its own .mpp intake: 2.9.0's 69 lines, and 90 new ones. The new lines hold the page state, the PowerPoint and the PDF to a calendar of the script's own
(it walks day by day) and to the % Complete, dates and names in the file's XML: your 18 tasks (whole, and in the window of line 5), your pair on Compare, `Hard_File.mpp` with `Hard_File_updated.mpp`, and the whole `Large_Test_File.mpp` on 36 slides;
every export restored into an empty page, both markings. Your tasks were run from the file's XML with Text4 and Flag13 added, because the project's copy does not hold those two fields. The same script on 2.9.0's test build:
the 69 old lines pass and all 90 new ones fail. With the script's own fiscal year moved to September, 18 of its lines fail; with its percents one too high, 11 do.
All ten lines above were done in Chromium by the menus and lists, Bright view, with no script error, and looked at; the PowerPoint was looked at in LibreOffice. Not tried: Windows, Edge, real PowerPoint, print, the dark views.

## Result (the operator)
Open.
