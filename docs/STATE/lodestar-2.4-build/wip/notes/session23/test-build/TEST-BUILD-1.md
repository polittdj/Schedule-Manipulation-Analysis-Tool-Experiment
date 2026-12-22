# LODESTAR 2.8.1 TEST 1: hand-over for the operator's test (lead A192, 2026-12-22)

**This is the merge gate for 2.8.1.** `LODESTAR-2.8.1-test1.zip` holds `LODESTAR.pyz` (commit `24f2a695` with only its version line changed: 61 members, one
line differs), `LODESTAR.bat` and `mpxj/` (keep it beside `LODESTAR.pyz`). It answers `LODESTAR 2.8.1 TEST1 2026-12-22 24f2a69`. Sums: `SHA256-test1.txt`.

## What to check (PASS or FAIL for each number)
1. **Version.** The page's bottom line reads `LODESTAR 2.8.1 TEST1 2026-12-22 24f2a69`.
2. **White and Grey on the page.** Load your .mpp. Format > Swimlane colours and backgrounds: make one swimlane White, another Grey. The whole swimlane
   changes; its bars and coloured edge keep their colour; every bar, date and name is easy to read.
3. **PowerPoint.** Export it and open it in PowerPoint. The White and Grey swimlanes look right and are easy to read.
4. **PDF.** The same in the PDF.
5. **Default.** "Default colours and backgrounds" in the same panel puts every swimlane back.
6. **Pushed by / Why on the page.** Compare, with a PRIOR and a CURRENT .mpp. Format > Show "Pushed by / Why". Each slipped line in CHANGE SUMMARY ends with
   "pushed by UID ..." or a reason.
7. **Pushed by / Why in the exports.** The PowerPoint and the PDF say the same.
8. **It turns off.** Format > Hide "Pushed by / Why": the CHANGE SUMMARY is as before.
9. **Narrow window.** Make the browser window about half the screen wide, then narrower. "Mark Unclassified" (or "Mark CUI"), Undo, Redo and Quit stay in view, and so
   do the purple bars at the top and the bottom.
10. **Nothing else moved.** With no new option chosen, your slide has the same tasks, dates, names and layout as in 2.8.0.

## Known in this test (disclosed)
- Dark, High contrast and Console: White is the slide's dark ground, Grey is faint.
- On Grey, a finished Gold, Orange or Teal bar and a Gold PRIOR outline are paler than on their own tint.
- On a busy Compare, "Pushed by / Why" moves more changes into "+N more in the change log". N is exact; Excel has every line.
- A Compare restored from an export needs both schedules loaded again to show "Pushed by / Why".
- 2.8.0 refuses a slide that uses either option (record format 7), by name.
- In a window under about 330 px high the opened handling notice is a sliver.

## Checked by the lead through this exact pyz
Unzipped clean, Python 3.10.20: `smoke4.py.txt`, 23 of 23, with `Hard_File_updated2.mpp` and `Hard_File_updated3.mpp` through its own .mpp intake. Not tried on Windows,
Edge or real PowerPoint.

## Result (the operator)
