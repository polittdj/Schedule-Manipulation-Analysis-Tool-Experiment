# LODESTAR 2.10.0 TEST 2: hand-over for the operator's test (lead A196, 2026-12-26)

`LODESTAR-2.10.0-test2.zip` holds `LODESTAR.pyz` (commit `39642c9` with only its version line changed), `LODESTAR.bat` and `mpxj/` (keep it beside `LODESTAR.pyz`). Sums: `SHA256-test2.txt`.

## What to check (PASS or FAIL for each number, and a screenshot of the bottom line of the page)
1. **Version.** Look at the bottom line of the page. It starts with `LODESTAR 2.10.0 TEST2 2026-12-26 39642c9`.
2. **One look.** On the Timeline, open your Large Test File .mpp with Swimlane field Text4 and Include flag Flag13. In every swimlane the finished part of a bar is the same black, and the % is the same bold black number on a small white tag.
3. **Hide and show.** Click Format > "Hide % complete": the black parts and the numbers go away. Click Format > "Show % complete": they come back just as they were.
4. **PowerPoint.** Click File > "Export PowerPoint" and open the new file in PowerPoint. You see the same black and the same white tags, and you can read every name that runs over the end of the black.
5. **Restore.** Click File > "Clear", then File > "Restore a slide…", press "Choose a file" inside that small box, and pick the PowerPoint from line 4. The same slide comes back, with the same black and the same white tags.

## Known in this test
- A finished task is black from end to end and has a check mark, not a number. A summary bar has a number and no black part.
- Beside a bar, the page puts the name on white too, so you cannot see the edge of the tag there. In PowerPoint the tag has square corners.
- If a PowerPoint from test 1 is still in your Downloads folder, the new one can get "(1)" in its name. Take the newest one.

## Checked before you got it (for the lead)
Python 3.10.20, a clean folder, real .mpp files through the zip's own converter. The old script (`session26/test-build/smoke10.py.txt`, unchanged) passes 171 of 171. The new one (`smoke11.py.txt`) passes 25 of 25, and test 1's zip fails all 25: it reads the painted colours of all ten swimlane colours on the page, in the PowerPoint and in the PDF.
The five lines were driven in Chromium, Bright view, and looked at. The project's copy of the file has no Text4 and no Flag13, so those 18 tasks came from the file's XML with the two fields added, in eight swimlanes. Not tried: real PowerPoint (LibreOffice was used), Windows, Edge, the dark views, print.

## Result (the operator)
Open.
