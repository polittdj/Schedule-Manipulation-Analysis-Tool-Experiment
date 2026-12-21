# LODESTAR 2.8.0 TEST 1: hand-over for the operator's test (lead A190, 2026-12-20)

**This is an early test, not the merge gate.** It carries items 11 (swimlane colours) and 8 (tasks and milestones added by
hand). Item 12 (the menus) is NOT in it: the new controls sit in the side panel for now, and stage 2 moves them into
menus. Test 2 will be the merge gate.

`LODESTAR-2.8.0-test1.zip` holds:
- `LODESTAR.pyz`: the build branch at commit `43e4b8a2`, with only its version line changed (diffed member by member: 61
  members, one line differs). It answers `LODESTAR 2.8.0 TEST1 2026-12-20 43e4b8a`.
- `LODESTAR.bat`.
- `mpxj/`: the 28 tracked files of `tools/mpxj`. **Keep the `mpxj` folder beside `LODESTAR.pyz`.** Java 17+ is needed
  for a .mpp.

The sha256 sums are in `SHA256-test1.txt`.

## Checked by the lead through this exact pyz, before hand-over
Unzipped clean and run on Python 3.10.20. The scripts are `smoke1.py.txt` and `smoke2.py.txt` in this folder (kept as .txt so the whole-tree lint skips them). Every line PASSED:
- `--version` and the page footer show the label, and it finds its own `mpxj` folder.
- The default export has no dashes and no colour record.
- Choosing **Rose** for a swimlane puts `A0334F` into the PowerPoint, and the page keeps the choice.
- Two items added by hand (a milestone in a NEW swimlane, a task in an existing one):
  - the PowerPoint draws them with a dashed outline and the legend "Added by hand (dashed outline)";
  - the Excel says "Added by hand";
  - the PDF exports;
  - the new swimlane is listed **last**.
- "Hide the mark" removes the dash and the legend entry, while Excel still says "Added by hand".
- An empty name is refused with "Nothing changed."
- Clear removes the hand items. Restoring the PowerPoint brings back both hand items AND the Rose choice.
- Undo removes the last hand item.
- `Large_Test_File.mpp` through this pyz's own .mpp intake (Text9 + Flag7): 71 tasks, then 72 with one item added by
  hand in a new 4th swimlane. **The hand item survives a re-map of the fields.**

## What to check (reply PASS or FAIL for each number, and what you saw)

1. **Version.** The page footer reads `LODESTAR 2.8.0 TEST1 2026-12-20 43e4b8a`.
2. **Colours now match.** Load your usual .mpp (Text4 swimlane, Flag13 flag). Export to PowerPoint. Each swimlane's colour
   on the page (Bright view) is the SAME colour as in the PowerPoint. In 2.7 they differed from the 2nd swimlane on.
3. **Change a colour.** In the side panel, under "2 · Shape the slide", pick a colour for one swimlane and press **Apply
   colours** (with scripts on, picking is enough). The page and the PowerPoint and PDF exports use the new colour.
   **Default colours** puts them all back.
4. **Add a task by hand.** In the side panel's **"Added by hand"** section, type a name, pick Task, a Start and a Finish,
   pick an existing swimlane, and press **Add**. The slide re-flows to hold it, with a **dashed outline**.
5. **Add a milestone in a NEW swimlane.** Same section: pick Milestone, one date, leave Swimlane on "New swimlane (below)",
   and type a new swimlane name. The new swimlane is drawn **last**.
6. **The mark switch.** Press **Hide the mark**. The dashes and the legend entry go from the slide, PowerPoint and PDF.
   The Excel export still says "Added by hand" in the Schedule column. Show it again.
7. **Survives your field changes.** With hand items on the page, change the Swimlane or Flag field and change it back. The
   hand items are still there.
8. **Restore.** Export PowerPoint, PDF and Excel, then use "Restore a slide" on each: the hand items, the mark setting and
   your colours come back. (LODESTAR 2.7 refuses these files by name.)
9. **Undo / Redo** after adding an item and after changing a colour.

## Known in this test (not defects of what it tests)
- The controls are still in the side panel; the menus are stage 2.
- On the dark views, swimlane colours are lighter shades of the same 10 colours (the exact export colours are too dark to
  see there). The Bright view and printing use the exact export colours.
- Hand items are on the **Timeline only**. Compare is always one PRIOR file against one CURRENT file.
- If 2.7.0 opens a 2.8 PowerPoint whose hidden record was stripped, it drops the hand items without saying so (the
  released 2.7 cannot be changed).
- The source line on the slide says "1 items" for a single item: a grammar slip that 2.7 has too (lead noted it for stage 2).

## PowerShell steps

```powershell
cd $HOME\Downloads
```

```powershell
Invoke-WebRequest -Uri "https://github.com/polittdj/Schedule-Manipulation-Analysis-Tool-Experiment/raw/claude/peaceful-pascal-8282le/docs/STATE/lodestar-2.4-build/wip/notes/session22/test-build/LODESTAR-2.8.0-test1.zip" -OutFile LODESTAR-2.8.0-test1.zip
```

```powershell
Get-FileHash LODESTAR-2.8.0-test1.zip -Algorithm SHA256
```

```powershell
Expand-Archive -Force LODESTAR-2.8.0-test1.zip LODESTAR-2.8.0-test1
```

```powershell
py -3 LODESTAR-2.8.0-test1\LODESTAR.pyz
```

## Result
The operator replied **"PASS"** (2026-12-20, ~21:05Z), a single word covering checks 1-9 of test 1 (pyz = `43e4b8a2`'s tree, zip sha256 `0a23924f…`). Test 1 is not the merge gate; test 2 is.
