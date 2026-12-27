# LODESTAR 2.7.0 TEST 2: hand-over for the operator's test (lead A189, 2026-12-20)

**This is the merge gate for build 2.** Your PASS on this test lets the lead squash-merge 2.7.0.

`LODESTAR-2.7.0-test2.zip` holds:
- `LODESTAR.pyz`: the build branch at commit `edec395` with only its version line changed (diffed member by member). It
  answers "LODESTAR 2.7.0 TEST2 2026-12-20 edec395".
- `LODESTAR.bat`.
- `mpxj/`: the 28 tracked files of `tools/mpxj`. **Keep the `mpxj` folder beside `LODESTAR.pyz`.** Java 17+ is needed
  for a .mpp.

The sha256 sums are in `SHA256-test2.txt`.

Smoke-tested by the lead from a clean unzip on Python 3.10.20:
- `--version` and the `/onepager` footer show the label;
- it finds its own `mpxj` folder;
- its own .mpp intake on Hard_File.mpp → Hard_File_updated.mpp gives the 16 rows below. 178 and 179 are pushed by 147.

What test 2 adds beyond test 1 (which you passed):
- **item 9:** a Timeline made from several schedules;
- **the verifier's fixes to item 2:** leveling delays, constraints, 24-hour calendars and inactive tasks;
- **two wording fixes:** debt A's notice, and four-digit years for 2069–2099.

## What to check (reply PASS or FAIL, and what you saw)

1. **Version.** The page footer reads `LODESTAR 2.7.0 TEST2 2026-12-20 edec395`.
2. **Item 9: a Timeline from several schedules.**
   1. On **Timeline**, load one .mpp and choose its Swimlane field and Flag field as usual.
   2. Click **"Add another schedule"** and add a second .mpp that has the same two fields. Two versions of one schedule
      are a good test: they share Unique IDs.
   3. Both files' tasks are drawn. A task with the same Unique ID in both files appears **twice**, once per file.
      Same-named swimlanes share one band.
   4. **Source line.** The slide and the PDF name every file. No bar label shows a file name.
   5. **Schedule column.** In the **DATA** drawer and in the Excel export, each row's file is in the **"Schedule"**
      column.
   6. **Data date.** It is the latest status date of the files. If one file records none, the red line is drawn at the
      computer's date and the page says so.
   7. **Refusals.**
      - A file that lacks the chosen Swimlane or Flag field is refused, and the message names the file and the field.
      - A **7th** schedule is refused by name. The limit is 6.
   8. **Removing a schedule.** Remove one schedule; the others keep their links and selections. Remove down to one, and
      the page is exactly the one-file Timeline.
   9. **Undo and redo** after adding and after removing a schedule.
   10. **Restore.** Export the two-schedule Timeline to PowerPoint, PDF and Excel, then restore each. All schedules come
       back. LODESTAR 2.6.0 refuses such a file by name, so open one with 2.6 if you still have it.
   11. **One file is unchanged.** A one-schedule Timeline's exports look exactly as in test 1.
3. **Item 2, after the verifier's fixes.**
   1. Compare `Hard_File.mpp` (prior) with `Hard_File_updated.mpp` (current) and open **DATA** or the Excel export.
   2. The values are in the table below. **178 and 179 changed** from test 1.
   3. If you can, check about 5 rows in MS Project with **Task Path → Driving Predecessors**, especially 178, 179 and
      157. This is still the only independent check of the rule.
4. **Debt A wording.**
   1. Load `Hard_File_updated4 24 hour calendar.mpp` on Timeline.
   2. UID 267 is 99 % complete, and its Stop date equals its Start. It is named under "Bars drawn without shading" as
      "in progress, the file's Stop date is not after its Start". The lead checked this through the test pyz's own .mpp
      intake. Plain `Hard_File_updated3.mpp` does not show it.
5. **Years 2069–2099.** In an Excel list, a date in 2075 is labelled with four digits (`3/1/2075`) and reads back as
   2075.

### Hard_File.mpp → Hard_File_updated.mpp: what test 2 should show (16 slipped tasks)

If your swimlane mapping includes summary tasks, their rows also appear, with "A summary task: …".

| Unique ID | Pushed by (Unique ID) | Why, in short |
|---|---|---|
| 94 | — | a Start No Earlier Than constraint dated on its start |
| 95 | — | its own duration or progress |
| 147 | 157 | |
| 148 | 184 | |
| 157 | — | a leveling delay (it grew from none) |
| 178 | **147** | (test 1 said "a leveling delay": the delay shrank while 147 moved 17 days) |
| 179 | **147** | (same as 178) |
| 180 | 147 | |
| 181 | 178 | |
| 184 | 187 | |
| 187 | — | no predecessor |
| 188 | 189 | |
| 189 | 181 | |
| 211 | 147 | |
| 386 | — | a leveling delay (it grew from none) |
| 387 | 386 | |

## What changed in item 2's rule since test 1 (lead rulings after the verifier; ADR-0578 will record them)

- **Leveling delay.** A task's leveling delay is counted in the relationship slack, in the delay's own format. This is
  how MS Project places a leveled task. "A leveling delay" is now the reason only when the delay itself grew, or when no
  predecessor that moved drives the task.
- **Constraints.**
  - A start constraint is the reason only when it actually holds the start: no working time between the constraint and
    the start, and the start moved or the constraint is new.
  - Finish No Earlier Than and Must Finish On, dated on the finish, now count as constraints.
- **Inactive tasks.** A slipped inactive task gets its own reason. It is never "no predecessor".
- **24-hour calendars.** On a 24-hour (one-block) calendar, a link, constraint or start between midnight and the
  project start's time of day is refused by name ("not traced"). The engine's clock misreads that window.

## Known issues (told up front)

- **Item 2's rule has no independent check yet.** Your Task Path check is it.
- **24-hour calendars.**
  - The engine's one-block calendar clock misreads midnight to the project start's time. That is why item 2 refuses
    those cases rather than guess.
  - On an unusual one-block calendar whose block does not start at the project start's time, a constraint can still be
    misjudged.
  - Neither case appears in any tracked file. The fix belongs to the engine, in a later build.
- **The "one working day" threshold uses the project calendar's day,** even for a task on a 24-hour calendar.
- **Restored Compare.** One opened from a LODESTAR file cannot show what pushed each task. It says by name that the two
  schedule files are needed again.
- **Several schedules.**
  - The Timeline holds at most 6.
  - Compare stays one prior file against one current file.
  - A record with several schedules (format 5) is refused by LODESTAR 2.6.0, by name.
- **"Add another schedule".** It appears once a schedule's fields are chosen. That control is the only difference on a
  one-file page.
- **Not tried on Windows Edge or Chrome, or in real PowerPoint.** The lead used headless Chromium and LibreOffice.

## PowerShell steps

```powershell
cd $HOME\Downloads
```

```powershell
Invoke-WebRequest -Uri "https://github.com/polittdj/Schedule-Manipulation-Analysis-Tool-Experiment/raw/claude/lodestar-2-7-build2-1797735945/docs/STATE/lodestar-2.4-build/wip/notes/session21/test-build/LODESTAR-2.7.0-test2.zip" -OutFile LODESTAR-2.7.0-test2.zip
```

```powershell
Expand-Archive -Force LODESTAR-2.7.0-test2.zip LODESTAR-2.7.0-test2
```

```powershell
Get-FileHash LODESTAR-2.7.0-test2\LODESTAR.pyz -Algorithm SHA256
```

```powershell
py -3 LODESTAR-2.7.0-test2\LODESTAR.pyz
```
