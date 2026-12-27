# LODESTAR 2.10.0 TEST 1: hand-over for the operator's test (lead A195, 2026-12-25)

**This is the merge gate for 2.10.0.** `LODESTAR-2.10.0-test1.zip` holds `LODESTAR.pyz` (commit `2a3cea7` with only its version line changed), `LODESTAR.bat` and `mpxj/` (keep it beside `LODESTAR.pyz`).
Sums: `SHA256-test1.txt`.

## What to check (PASS or FAIL for each number, and a screenshot of the bottom line of the page)
Start on the Timeline with your Large Test File .mpp. Swimlane field: Text4. Include flag: Flag13. Do the lines in order: each one starts where the last one stopped.
A box covers part of the slide. Close it with the × in its corner to see the whole slide.
1. **Version.** Look at the bottom line of the page. It reads `LODESTAR 2.10.0 TEST1 2026-12-25 2a3cea7`.
2. **Fiscal years.** Format > Timescale… : set Middle row to "Quarters: Q1" and Years run to "October to September (fiscal years)", then press "Apply". You see three rows above the swimlanes: fiscal years, quarters, months.
   FY2025 and its Q1 both start at October.
3. **How a row is written.** In the same box set Bottom row to "Months: January" and press "Apply": the months are written whole. Now set it to "Months: J" and press "Apply": each month is one letter. No bar moves.
4. **A row that does not fit.** Set Bottom row to "Days: 4" and press "Apply". The slide keeps its years and quarters. Under Bottom row the box says why: "Days are not shown. This slide covers 13 months. Days written “1/4” fit up to 44 days. Months fit."
5. **Days.** Format > Date window… : From 01/15/2025, To 04/15/2025, press "Apply dates". Then Format > Timescale… : Top row "Months: January", Middle row "Weeks: Jan 3", Bottom row "Days: 4", press "Apply".
   Every day has its number, and a bar that finishes 3/3/25 ends under the 3 of March.
6. **% complete.** Put the slide beside MS Project and show its "% Complete" column. Each bar that is started and not finished has the same number after its name, summary bars too. A bar at 0 % and a finished bar have no number.
7. **Hide and show.** Format > "Hide % complete": the numbers and the dark shading go away. Format > "Show % complete": both come back.
8. **PowerPoint.** File > Export PowerPoint, and open it in PowerPoint. The rows, the bars and the numbers are the same as on the page. No word is cut off or lies over another.
9. **Restore.** File > Clear: the slide is gone. Then File > Restore a slide… > "Choose a file", and pick that PowerPoint. The same slide comes back: rows, dates and numbers.
10. **Compare and the marking.** Open Compare, choose a PRIOR and a CURRENT .mpp, and choose Text4 and Flag13 for both. It starts with years over months, not with the Timeline's rows: set them as in line 2.
    Then click "Mark Unclassified" and File > Export PDF: "Unclassified • no CUI controls asserted" is at the top and the bottom of every page.

(Click "Mark CUI" when you are done.)

## Known in this test
- After "Apply" the longest unit is always on top, so the lists can change places. The same unit in two rows is refused: the box says "Nothing changed." and keeps your choices, so that you can put one right.
- Choices you did not apply are lost when you go to the other page or load the page again.
- Hiding the % complete does not take it out of a file. Who has the PowerPoint, PDF or Excel file can still find the numbers in it.
- The dark shading and the number are two different things: the shading ends at the task's Stop date. A summary bar has a number and no shading.
- The number takes room, so a crowded slide can come out in smaller type. "Hide % complete" gives the larger type back.
- Three rows are in small type (6 points), so that no bar has to move.
- A short piece of a period at the edge of the slide, or beside the red line, can be named without its year (`H1`) or not at all.
- In the PowerPoint and the PDF the lines of the timeline stop at the swimlanes, and both markings are in purple letters. On the page the Unclassified strip is green.
- A message at the bottom right goes away after about four seconds, also a long one.
- LODESTAR 2.9.0 cannot open a slide with rows of its own, or with the % complete hidden. It says so.
- If your copy of the file is not from the same day as the project's, the years, the sentence in line 4 and the bars of line 5 can be a little different.

## Checked before you got it
The zip was unpacked into a clean folder and run on Python 3.10.20. A script (`smoke10.py.txt`) loaded real .mpp files and checked 171 things, and all 171 passed: the 69 of the last test and 102 new ones.
The rows were held to a calendar of the script's own, and the numbers, dates and names to the schedule file: on the page, in the PowerPoint and in the PDF. Every export was restored into an empty page, and both markings were checked.
The same script on 2.9.0 passes the 69 old checks and fails all 102 new ones. With a wrong fiscal year put into the script 21 checks fail, and with wrong numbers 11.
All ten lines above were also driven in Chromium through the menus, lists and buttons, in the Bright view, and the screenshots were looked at, except that the PowerPoint was looked at in LibreOffice and the numbers of line 6 were held to the file, not to MS Project.
The project's copy of your file does not hold Text4 and Flag13, so your 18 tasks were run from the file's XML with those two fields added. Not tried: Windows, Edge, real PowerPoint, MS Project, print, the dark views.

## Result (the operator)
Open.
