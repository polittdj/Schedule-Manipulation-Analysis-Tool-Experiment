# LODESTAR 2.8.0 TEST 3: hand-over for the operator's test (lead A191, 2026-12-21)

**This is the merge gate for build 3.** It replaces test 2: the operator asked for the swimlane bands to be fixed before the merge.

`LODESTAR-2.8.0-test3.zip` holds `LODESTAR.pyz` (commit `f70ee61` with only its version line changed: 61 members, one line differs),
`LODESTAR.bat` and `mpxj/` (keep it beside `LODESTAR.pyz`). It answers `LODESTAR 2.8.0 TEST3 2026-12-21 f70ee61`. The sha256 sums are in `SHA256-test3.txt`.

## What changed since test 2
- **The bands.** A swimlane's colour across the chart is 16 % (was 7 %), its name block 28 % (was 16 %), on the page, in the PowerPoint
  and in the PDF. In Dark, High contrast and Console a few colours are slightly lighter. On the page every bar and milestone has a thin outline.
- A damaged LODESTAR file with an impossible character in a hand item's name is refused by name (it could break the page).
- A hand item outside the date window is said once to be "added by hand" in the notes (it said it twice).

## What to check (PASS or FAIL for each number)
1. **Version.** The page footer reads `LODESTAR 2.8.0 TEST3 2026-12-21 f70ee61`.
2. **Bands on the page.** Load your .mpp. Each swimlane's colour runs across the whole chart, and is strong enough for you.
3. **All four views.** Bright, Dark, High contrast, Console: the bands are clear, and every bar, date and name is easy to read.
4. **PowerPoint and PDF.** Export both. The bands look like the page's (Bright), and everything on them is easy to read.
5. **Compare.** The same on Compare, on the page and in one export.
6. **Your colours.** Format, Swimlane colours…, pick another colour for one swimlane: the band, the name block and the bars all follow.
7. **Nothing else moved.** Your slide has the same tasks, dates, names and layout as in test 2.

## Known in this test (disclosed)
- The white edge around labels shows more on a stronger band.
- Everything under "Known in this test" in TEST-BUILD-2.md still stands.
- A slide with ONLY hand-added items still says "Source: Added by hand" with the mark hidden: it has no other source to name.
- On Compare, a dashed PRIOR outline that lies wholly under its CURRENT bar is hard to see, as in the PowerPoint and the PDF.
- In a browser window narrower than about 1,200 pixels the marking switch is out of view (2.7 needed 1,240). Ctrl+K offers the same switch.

## Checked by the lead through this exact pyz, before hand-over
Unzipped clean, Python 3.10.20: smoke1 (20 of 20) and smoke3 (4 of 4; the same script FAILS on test 2) pass; `Large_Test_File.mpp` through its own .mpp
intake, a hand item surviving a re-map; the slide looked at in all four views. Not tried on Windows, Edge or real PowerPoint.

## Result (the operator)
2026-12-21, per line: 1 PASS · 2 PASS · 3 PASS · 4 PASS · 5 PASS · 6 PASS · 7 PASS. The PASS covers the pyz of `f70ee61` (zip sha256 `7d9568bb…`).
