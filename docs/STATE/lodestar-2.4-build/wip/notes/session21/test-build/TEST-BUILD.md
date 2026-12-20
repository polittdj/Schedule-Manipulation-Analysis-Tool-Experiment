# LODESTAR 2.7.0 TEST 1: hand-over for the operator's test (lead A188, 2026-12-20)

Smoke-tested by the lead before hand-over:
- unzipped into a clean folder and run on Python 3.10.20, it answers `--version` with the label;
- `/onepager` shows the label in its footer;
- it finds its own `mpxj` folder;
- through its own .mpp intake, Hard_File.mpp → Hard_File_updated.mpp gives exactly the 16 rows below. The golden MS Project XML gives the same.

UID 385's finish moved within 8/18 (08:00 to 17:00), so Compare does not count it as slipped: the rule is the finish's calendar date.

CI on ffdc0a2: every test shard green except two known cells.
- The sheet-word census: fixed in 66f712b, tests only.
- The installer lockstep: red by design until close-out's rebuild, as in build 1.

Two POLARIS² caption-layout browser tests fail in the build container on pristine main as well (font metrics). They are not build 2's.

`LODESTAR-2.7.0-test1.zip` holds:
- `LODESTAR.pyz`: the tree at commit `ffdc0a2 (tree identical in src to the build branch head; later commits touch tests only)` with only its version line changed. It answers "LODESTAR 2.7.0 TEST1 2026-12-20 ffdc0a2".
- `LODESTAR.bat`.
- `mpxj/`: the tracked files of `tools/mpxj`.

The sha256 sums are in `SHA256.txt`. **Keep the `mpxj` folder beside `LODESTAR.pyz`.** Java 17+ is needed for a .mpp.

This is test build **1 of 2** for build 2. It carries:
- item 2 (which predecessors pushed each slipped task);
- item 10 (added fields go to Excel only);
- debt A (a bar in progress with no Stop is named);
- debt B (two-digit years);
- build 1's F1 fix (a typed year before 1000), which no operator test has covered yet.

Item 9 (a Timeline from several schedules) is **not** in it. It comes in test build 2.

## What to check (reply PASS or FAIL, and what you saw)

1. **Version.** The page footer or about line reads `LODESTAR 2.7.0 TEST1 2026-12-20 ffdc0a2`.
2. **Item 10: added fields go to Excel only.**
   1. Timeline: load any .mpp and add one or two fields with **"Add an Excel column"**.
   2. Check that NO bar label on the page, the PowerPoint or the PDF shows those values.
   3. Check that the Excel export has a column for each added field.
   4. Then try the same on Compare with two .mpp files.
3. **Item 2: which predecessor pushed each slip.**
   1. Compare `Hard_File.mpp` (prior) with `Hard_File_updated.mpp` (current).
   2. Open **DATA**. Both tables end with **"Pushed by (Unique ID)"** and **"Why"**.
   3. The Excel export ends with the same two columns.
   4. The PowerPoint and PDF show neither.
   5. The values LODESTAR should show are in the table below. If you can, check about 5 of them in MS Project: select the task, then **Task Path → Driving Predecessors** (or Task Inspector). Tell me any that differ. Until this check is done, the rule is UNVERIFIED.
4. **Debt B: two-digit years** (an Excel list).
   1. A date typed `3/1/75` now reads **1975**. 2.6 read it as 2075.
   2. A date typed `3/1/0026` reads as the year 26. It is labelled `3/1/0026`, not `3/1/26`, and a notice names the row.
5. **Build 1 still works.** The Schedule column, the slack columns, and a typed data date (calendar button and typed) all work.

### Hard_File.mpp → Hard_File_updated.mpp: what LODESTAR should show (16 slipped tasks)

| Unique ID | Pushed by (Unique ID) | Why, in short |
|---|---|---|
| 94 | — | a Start No Earlier Than / Must Start On constraint |
| 95 | — | its own duration or progress: its driving predecessors did not move |
| 147 | 157 | |
| 148 | 184 | |
| 157 | — | a leveling delay |
| 178 | — | a leveling delay |
| 179 | — | a leveling delay |
| 180 | 147 | |
| 181 | 178 | |
| 184 | 187 | |
| 187 | — | no predecessor (no logic link into it) |
| 188 | 189 | |
| 189 | 181 | |
| 211 | 147 | |
| 386 | — | a leveling delay |
| 387 | 386 | |

**Amended after build 2's verifier (finding F1, lead A189's ruling; this is NOT what test 1's pyz shows).**
From test build 2 on, a task's leveling delay is counted in the relationship slack, in the delay's own format.
- **178** and **179** are then pushed by **147**. Their delays shrank, and 147 moved 17 days. Test 1 showed "a leveling delay" for both.
- **157** and **386** still show "a leveling delay": theirs grew from none.
- Every other row above is unchanged.

## The rule item 2 uses, in plain words

For each slipped task (its finish is later in the current file), LODESTAR looks at its **immediate** predecessors in the current file. "Driving" means the predecessors with the least relationship slack, when that is under one working day. "Pushed" means a driving predecessor whose finish (for FS and FF links) or start (for SS and SF links) moved later since the prior file. Every tie is listed.

A task that was **already started in the prior file** can only be pushed through an FF or SF link: its start is history. A task that started **between** the two files is judged on all its links.

When no predecessor qualifies, the "Why" column gives a named reason, never a guess.

## Known issues (told up front)

- **Item 2 has no independent check yet.** Only its per-link arithmetic is checked, against SSI's own numbers (99 of 99 links). Your Task Path check is the only independent check of the rule.
- **A restored Compare cannot show what pushed each task.** This means one opened from a LODESTAR PowerPoint, PDF or Excel file. It says by name that the two schedule files are needed again. This is by design, and the export record is unchanged.
- **Debt A is hard to see from MS Project.** Every task MS Project writes in progress carries a Stop date. Only generator-written XML lacks one, so with your own .mpp files you will probably never see the new notice.
  - **Corrected after build 2's verifier (finding F6).** The sentence above is wrong. MS Project can write a Stop date that is not after the task's Start. EVM1's Unique ID 17 is one: 99 % complete, with its Stop on its Start. Hard_File_updated3_24hr's and Hard_File_updated4_24h's Unique ID 267 are others. So the notice CAN appear for your own files. In test 1 it said "the file records no Stop date" even for such a task, which is false. From test build 2 on, such a bar gets its own words: "in progress, the file's Stop date is not after its Start".
- **Debt B changes how some list dates read.** A two-digit year 69–99 now reads as 19xx in every spelling. This also changes POLARIS²'s One-Pager, which shares the reader.
- **The cap on added fields is still 6.** Its messages now say "Excel columns".

## PowerShell steps

```powershell
cd $HOME\Downloads
```

```powershell
Invoke-WebRequest -Uri "https://github.com/polittdj/Schedule-Manipulation-Analysis-Tool-Experiment/raw/claude/lodestar-2-7-build2-1797735945/docs/STATE/lodestar-2.4-build/wip/notes/session21/test-build/LODESTAR-2.7.0-test1.zip" -OutFile LODESTAR-2.7.0-test1.zip
```

```powershell
Expand-Archive -Force LODESTAR-2.7.0-test1.zip LODESTAR-2.7.0-test1
```

```powershell
Get-FileHash LODESTAR-2.7.0-test1\LODESTAR.pyz -Algorithm SHA256
```

```powershell
py -3 LODESTAR-2.7.0-test1\LODESTAR.pyz
```
