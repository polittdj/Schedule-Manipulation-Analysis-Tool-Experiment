# LODESTAR 2.8.0 TEST 2: hand-over for the operator's test (lead A190, 2026-12-21)

**This is the merge gate for build 3.** Your PASS on each numbered line lets the lead finish and squash-merge 2.8.0.

`LODESTAR-2.8.0-test2.zip` holds:
- `LODESTAR.pyz`: the build branch at commit `88a683f7`, with only its version line changed (diffed member by member: 61
  members, one line differs). It answers `LODESTAR 2.8.0 TEST2 2026-12-21 88a683f`.
- `LODESTAR.bat`.
- `mpxj/`: the 28 tracked files of `tools/mpxj`. **Keep the `mpxj` folder beside `LODESTAR.pyz`.** Java 17+ is needed
  for a .mpp.

The sha256 sums are in `SHA256-test2.txt`.

## What test 2 adds beyond test 1 (which you passed)
- **Item 12: the title bar.** File · Edit · View · Format · Data · Help menus. Anything that needs typing opens a panel
  under the bar. The side panel only appears while a REQUIRED field is missing: the file, or a schedule's Swimlane and
  Flag fields. Once those are set, the slide takes the full width.
- **The verifier's fixes:**
  - with the mark OFF, the slide's source line no longer says "(1 added by hand)";
  - with scripting off, a refused first logic link now shows its message;
  - a hand item's name with an invisible control character is refused by name, instead of breaking the PowerPoint;
  - a link to a deleted schedule task never jumps onto a hand item with the same name;
  - several restore paths are now pinned by tests.

## Checked by the lead through this exact pyz, before hand-over
Unzipped clean and run on Python 3.10.20. All of test 1's lines PASS again (colours, hand items, mark, restore, undo, and
`Large_Test_File.mpp`, where a hand item survives a re-map: 72 items). Also PASS:
- mark off → no "added by hand" on the slide's source line; mark on → "(1 added by hand)";
- a control character in a name is refused, and PowerPoint still exports;
- the menu bar is served with all six menus;
- the marking switch is in the header, not in a menu.

## What to check (reply PASS or FAIL for EACH number, and what you saw)

1. **Version.** The page footer reads `LODESTAR 2.8.0 TEST2 2026-12-21 88a683f`.
2. **Menus.** Across the top under the header there are File · Edit · View · Format · Data · Help. Each opens and closes
   with a click. Esc closes it.
3. **Only required fields on the page.**
   - With nothing loaded, the side panel asks for a file.
   - Load your .mpp: it asks for the Swimlane and Flag fields (Text4 / Flag13).
   - Once those are chosen, the side panel is gone and the slide fills the width.
4. **Always on screen:** the marking switch (Mark Unclassified / CUI) in the header, both CUI bars, the Data date, and Undo
   and Redo.
5. **File menu.** Export PowerPoint, Excel and PDF each download. Print prints every slide with the CUI bars.
   Restore a slide… opens a panel and works.
6. **Format menu.**
   - Title…, Date window… and Swimlane colours… each open a panel that works.
   - Show / hide the "added by hand" mark works.
   - With the mark hidden, the PowerPoint's and PDF's source line has no "(… added by hand)".
7. **Edit menu.** Add task or milestone… opens the panel, and adding works, including a new swimlane drawn last. Logic
   links… opens the links panel, and adding a link works.
8. **Data menu.** Excel columns… and Risks open their panels. On Compare, Swap and Driving slack… are there.
9. **View and Help.** The four views switch. Full screen, DATA table, Change history, Tour and Keyboard shortcuts work.
   The Tour opens the right menu or panel at each step.
10. **Compare page.** Load a PRIOR and a CURRENT .mpp. The same menus, the side panel only while fields are missing, and
    your swimlane colours applied by name on both pages.
11. **Test 1 still holds.** Colours match the PowerPoint, and hand items get a dashed outline. Restore brings back the
    hand items and your colours.

## Known in this test (disclosed, not defects of what it tests)
- **Single-item source lines say "1 items".** Ruling R-42 froze those words in every export, and 2.7 says the same.
- **2.7.0 drops hand items silently** from a 2.8 PowerPoint whose hidden record was stripped. The released 2.7 cannot
  change.
- **Hand items are on the Timeline only.** There is no re-ordering of swimlanes and no editing of a hand item (remove and
  add it again).
- **A slide Title with an invisible control character can still break the PowerPoint.** This was also in 2.7; it is
  backlog.
- **With scripting off, a menu stays open over the panel it opened** until its name is clicked again.
- **Tested in headless Chromium only**, not Edge or Chrome on Windows.

## PowerShell steps

```powershell
cd $HOME\Downloads
```

```powershell
Invoke-WebRequest -Uri "https://github.com/polittdj/Schedule-Manipulation-Analysis-Tool-Experiment/raw/claude/peaceful-pascal-8282le/docs/STATE/lodestar-2.4-build/wip/notes/session22/test-build/LODESTAR-2.8.0-test2.zip" -OutFile LODESTAR-2.8.0-test2.zip
```

```powershell
Get-FileHash LODESTAR-2.8.0-test2.zip -Algorithm SHA256
```

```powershell
Expand-Archive -Force LODESTAR-2.8.0-test2.zip LODESTAR-2.8.0-test2
```

```powershell
py -3 LODESTAR-2.8.0-test2\LODESTAR.pyz
```

## Result (the operator, 2026-12-21, verbatim per line)
1 PASS · 2 PASS · 3 PASS · 4 PASS · 5 PASS · 6 "PASS but I want you to add White as a color for a swimlane as well as
Grey." · 7 PASS · 8 PASS · 9 PASS · 10 PASS · 11 PASS. The PASS covers the pyz of `88a683f7` (zip sha256 `325d7fcf…`).
Also confirmed on their machine: the Desktop shortcut runs `py.exe -3 "…\Downloads\LODESTAR-2.8.0-test2\LODESTAR.pyz"` with
icon `%LOCALAPPDATA%\LODESTAR\LODESTAR-compass.ico,0` (the archive re-points it on its first run; build 3 did not change the
icon or shortcut code). Weekly usage 94 % at this report.
