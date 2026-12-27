# DELIVERY-PROBE — RETURN (session 20, lead A186), 2026-12-18 ~15:30-16:00Z

I stood in for the operator. Everything below was measured on the HAND-OVER, not on the repo's src.
Hand-over: `deliver/LODESTAR-2.5.0.zip` sha256 5fc11513…a9ec4 (= SHA256.txt). It holds LODESTAR.pyz
sha256 4f34c4f2…cf1b (= the frozen archive) and mpxj/ (classes, lib, MpxjToMspdi.java, setup.sh,
setup.ps1). It holds NO README. Unpacked into `probe/dp/`. The program was run as
`python3 -I LODESTAR.pyz` (3.13.18) and `python3.10 -I LODESTAR.pyz` (3.10.20), each from `probe/dp`,
each with `env -i` and a fresh HOME that holds a Desktop folder. It was driven over HTTP and with
Playwright 1.63 + Chromium 158 (headless). No byte under src/ was touched. The patch is empty (0 bytes).

## THE FILE (a premise fell)
**None of the tracked Large Test File copies has Text4 or Flag13 populated.** I converted all seven
with the delivered mpxj (the five under `00_REFERENCE_INTAKE/mpp/`, `SRA Large Test File2.mpp` at the
root and the one under `ssi/`). None of them defines or carries Text4 or Flag13: the Timeline page's
swimlane list offers 27 fields with no Text4, and its include list offers 16 flags with no Flag13. The
memory note (project_operator_lodestar_setup…, 2026-12-10) and session15/operator-probe/PROBE.md agree.
The operator's edited copy (sha256 b196f7b4…) is in no tracked file and nowhere on this machine.
So I used two files:
- **`00_REFERENCE_INTAKE/mpp/Large Test File.mpp`** (status date 2025-02-07, 2,126 tasks). It went
  through the real .mpp path with a STAND-IN mapping: swimlane "IPT/ SUB (Text9)", include
  "Critical Path Flag (Flag7)".
- **A stand-in XML** (`probe/xml/LTF_Text4_Flag13.xml`). It is that file converted by the delivered
  mpxj, with Text4 (FieldID 188743740, alias "Swimlane") = "TEST" and Flag13 (188743974) = 1 added on
  the 18 UIDs PROBE.md lists for the operator's file (15 tasks and 3 summaries). On it the lists
  offer "Swimlane (Text4)" and "Flag13". This is the operator's exact mapping, but read from XML, not
  from .mpp. Whether their .mpp gives the same was NOT checked here (UNVERIFIED).

## (1) The console (3.13 and 3.10 print the same lines)
```
LODESTAR 2.5.0 — One-Pager Studio
Created by … (the credit line)
Running at http://127.0.0.1:8711/onepager (this computer only — nothing you load leaves it; no AI).
Leave this window open while you work. Close it, press Ctrl+C, or press Quit on the page to stop.
The .mpp converter is …/probe/dp/mpxj (MpxjToMspdi.class sha256 db634566a65ad7e1…), the converter this LODESTAR was built with.
A Desktop shortcut “LODESTAR” was created (…/home313/Desktop/LODESTAR.desktop) — double-click it to start LODESTAR from now on.
No browser was opened: open http://127.0.0.1:8711/launch in your browser.   (Linux, headless only)
```
After Quit: "Read with the .mpp converter at … the converter this LODESTAR was built with." (once per
conversion), then "LODESTAR stopped.". The launch page shows "LODESTAR 2.5.0". The page footer shows
"LODESTAR 2.5.0 · Created by …".

## (2) `--shortcut` over an older archive
I built the older state from session17's `LODESTAR-2.5.0-TEST-CONV.zip`. Its archive (sha256 58268c3c…)
prints "LODESTAR 2.5.0 TEST 2026-12-11 CONV". Its first run wrote `Icon=…/lodestar/LODESTAR.png` (the
star) and a marker that names its own path.
- **New archive in a DIFFERENT folder, no flag**: it rewrites the shortcut by itself. Exec and Path
  name the new archive, `Icon=…/LODESTAR-compass.png`, and the console says "A Desktop shortcut
  “LODESTAR” was created …".
- **New archive copied OVER the old one (same path), no flag**: the console says NOTHING about the
  shortcut, and `Icon=` stays on `LODESTAR.png` (the star). This is R-189's premise, confirmed.
- **The same, then `--shortcut`**: the console says "A Desktop shortcut “LODESTAR” was created …",
  `Icon=…/LODESTAR-compass.png`, Exec names the archive, and the marker names the archive.
- The icon PNG is 256x256 RGBA, sha256 2fca273d…. **I read it: a nautical compass.** It has a gold
  bezel, eight ticks, an "N" on the bezel at the top, a red north and pale south needle standing
  upright, and a gold pivot (drawing A). It is not a star. The old `LODESTAR.png` (sha e4f5e187…) is
  the four-point star, and it is left on disk.
- Windows (.lnk, .ico, Explorer's icon cache): UNVERIFIED. There is no Windows host.

## (3) Upload, mapping, data date
- The .mpp uploads through the page's file input in about 7 s. The page answers "Nothing is drawn
  yet: choose the field that names each task's swimlane and the flag that marks the tasks to draw."
  The data date shows 02/07/2025, which is the file's StatusDate 2025-02-07T17:00. It is not marked
  as chosen.
- **Stand-in mapping (Text9 / Flag7)**: "3 swimlanes, 4 milestones and 67 activities on one slide —
  2024 to 2026." There are 4 flagged tasks left out (UID 150, 7510, 7511, 7512 "no swimlane value"),
  and 1 bar is unshaded (6997, a work stoppage).
- **Operator's mapping (Text4 / Flag13, stand-in XML)**: "1 swimlanes, 0 milestones and 18 activities
  on one slide — 2024 to 2025." (the "1 swimlanes" grammar is the known OLD-7). The subtitle is
  "Prepared 2026-12-18 · data date 2025-02-07 · 18 items · 1 swimlane · 0 milestones · 18 activities".
  The sub reads "the data date is 2025-02-07 (the file's status date)". Notice: "4 bars are drawn
  without shading … LODESTAR does not draw work stoppages yet." (6997, 5541, 5540, 5543 — the four
  split bars PROBE.md found in MS Project). The 3 summaries ARE drawn: MS Project hides them, as on
  2026-12-10.
- Typed date **with the page's fill** (one value set at once): 2025-03-14. Toast: "Data date set:
  2025-03-14. The red line, its caption and the legend follow it on both One-Pager pages and in every
  PowerPoint." The sub says "(set with the Data date control)". A button "File's status date"
  appears. Clicking it gives "Data date cleared — on this page the red line is drawn at the file's
  status date, 2025-02-07; each page follows its own schedule's status date, or the computer's date
  where it has none." The date is back to 2025-02-07, not chosen.
- **TYPED KEY BY KEY, as a person does, it goes wrong.** See ANYTHING THAT LOOKED WRONG, item 1.

## (4) Compare, Swap, the reversed-roles alert
I loaded PRIOR = Large Test File2.mpp (status 2025-03-10) and CURRENT = Large Test File.mpp
(2025-02-07), both .mpp, both with the Text9 / Flag7 mapping. Measured:
- The roles alert is on the page (it is not on the slide): "The CURRENT schedule's status date
  (2025-02-07) is earlier than the PRIOR's (2025-03-10). The data date follows the CURRENT schedule —
  Swap if the roles are reversed."
- Takeaway: "0 slipped, 70 pulled in, 0 unchanged, 1 new, 0 removed — …". The data date is 2025-02-07.
- Swap gives the toast "Prior and current swapped. The data date is now the CURRENT schedule's status
  date, 2025-03-10." Takeaway: "70 slipped, 0 pulled in, 0 unchanged, 0 new, 1 removed — Large Test
  File.mpp → Large Test File2.mpp. Worst slip: iq9bjqBZvH9Bj6912271 +945 cal d." The alert is gone.
  The deck has 2 slides ("slide 1 of 2").
- With a typed date under reversed roles, the alert drops its middle clause: "… earlier than the
  PRIOR's (2025-03-10). Swap if the roles are reversed."

## (5) Print (Letter, 792 x 612 pt, landscape)
Each sheet's text was read with pdftotext and the markings were counted per sheet.

| Page / way | Sheets | Marking bars on each sheet |
| --- | --- | --- |
| Compare, browser print (CUI) | 2 | 2 x "CONTROLLED UNCLASSIFIED INFORMATION • CUI" on each |
| Compare, the page's Print button (CUI) | 2 | 2 x CUI on each |
| Compare, Mark Unclassified, then print | 2 | 2 x "UNCLASSIFIED • NO CUI CONTROLS ASSERTED" on each |
| Compare, back to CUI | 2 | 2 x CUI on each |
| Compare, /api/state aborted (slides never arrive) | 1 | 2 x CUI, and the words "LODESTAR has not finished loading this deck's slides. Nothing of the deck was printed. Wait a moment, or reload the page, and print again." |
| Compare, printed while /api/state is held | 1 | the same not-loaded sheet |
| Compare, the same page after the answer is released | 2 | 2 x CUI on each |
| Timeline (1 slide), all seven ways | 1 | 2 x CUI (Unclassified when switched), plus the source line |

Each Compare sheet carries the source line "Prior: Large Test File.mpp · Current: Large Test
File2.mpp · 71 rows · moves in calendar days · generated 2026-12-18 by LODESTAR". "Browser print" =
Chromium's print-to-PDF (page.pdf). It is not a hand-driven Ctrl+P dialog (PRT-V did that one).

## (6) Exports, then restore
The Timeline page's downloads are named "LTF Text4 Flag13.pptx" (1 slide), "LTF Text4 Flag13.pdf"
(1 page, 960 x 540) and "one-pager-list.xlsx". The Compare page's are "Large Test File → Large Test
File2.pptx" (2 slides), the same name .pdf (2 pages) and "one-pager-compare.xlsx". All open as zip
with testzip clean. Each pptx slide carries "Controlled Unclassified Information • CUI" twice, and
each PDF page carries CUI twice. Workbook sheets:
- Timeline: One-Pager items, Flagged tasks left out, Notes, LODESTAR, List / Schedule / Links (restore).
- Compare: Compared items, Change log, Per-swimlane summary, Collisions, Completion changes, Notes,
  How each schedule was read, LODESTAR, Prior / Current list and schedule, and Links (restore).

**Each of the 6 files was restored into its own FRESH LODESTAR process on Python 3.10** (a new HOME
each time):
- All 6 answered HTTP 200.
- Each landed on its own page: Compare files on /onepager-compare, Timeline files on /onepager.
- Title, takeaway and data date match the export: Compare 2025-03-10 and 2 slides; Timeline
  2025-02-07 and 1 slide. Not chosen. Marking CUI.
- Toast, for example: "Restored the Timeline slide from LTF_Text4_Flag13.xml: 18 item(s). No data
  date was set in the export: each page draws its schedule's status date, or the computer's date
  when its schedule has none (this page: 2025-02-07). Marking CUI applied to both pages." This is
  E8's ruled wording.

## (7) Duration extra
I added the extra with "Add a field…" → "Duration".
- Timeline (operator mapping), verbatim bar labels on the page AND in the pptx:
  "4ivItsonCrTGke19i41Z · Duration (d = 8 h) 154 d" and "LhqIvyBzzdwllIHwrPz2 · Duration (d = 8 h) 104 d".
  The table heading is "Duration (d = 8 h)", and the workbook heading is "Duration (d = 8 h)".
- Compare: "UumEMUqxjwvZXtHBx1rg · Duration (d = 8 h) 3.08 d". The table headings are "Prior Duration
  (d = 8 h)" and "Current Duration (d = 8 h)".
- Oracle check: ElementTree on the converted XML gives UID 5542 = PT1232H0M0S / 8 h = 154 d, and
  UID 7391 (Large Test File2) = PT24H39M0S = 3.08 d. Both match.
- Slide count WITHOUT → WITH the extra: Timeline 1 → 1, Compare 2 → 2 (page and pptx agree). On these
  files the count did not move. R-193 N1's 2 → 3 is on other files.
- The workbook's "LODESTAR" sheet carries the internal key "std:Duration" beside the heading. This is
  the record, not a user heading.

## (8) Hostile inputs
- **Data date 9999-12-31, set in one go**: refused. "Data date not applied — a slide draws dates
  from 0002-01-01 to 9998-12-31 only." The field returns to the previous date. Nothing breaks and
  there is no HTTP 500.
- **Data date 12/31/9999 typed key by key**: the refusal never comes. See WRONG item 1.
- **Year mistyped 0026 in a list cell** (the template, Boots 2 Finish, start 3/28/2028). The reading
  depends on how the year is written:
  - "3/28/0026" is read as **2026** with no word. Shown: "row 3 (Flight Manifests · Boots 2): finish
    before start — dates swapped". The slide reads "— 2026 to 2028".
  - "0026-03-28" and "Mar 28 0026" are read as **year 26**. Shown: the same single "finish before
    start — dates swapped" line, and the takeaway "3 swimlanes, 3 milestones and 3 activities on one
    slide — 26 to 2028." The bar runs from 0026-03-28, and **its start label reads "3/28/26"**. The
    scrubber caption reads "3/1/26 – 3/31/28". See WRONG item 2.
  - A start cell "4/20/0026" is read as 2026 with no word at all.

## (9) No mpxj folder / no Java
- **No mpxj beside the archive.** The console says: "The .mpp converter was not found: there is no
  mpxj folder beside LODESTAR (the folder that holds classes/MpxjToMspdi.class and lib)." Uploading
  the .mpp gives the toast: "The .mpp converter was not found: there is no mpxj folder beside
  LODESTAR (the folder that holds classes/MpxjToMspdi.class and lib). Keep the whole mpxj folder
  (classes and lib) beside LODESTAR.pyz, or set LODESTAR_MPXJ to it; a native .mpp also needs Java 17
  or newer. Or load the schedule with none of this: in MS Project choose File > Save As > XML Format
  and load that .xml file, which needs nothing but Python."
- **PATH trimmed to /usr/local/bin alone: the .mpp STILL READ** ("Read Large Test File.mpp: 2,126
  tasks…"). This is by design: the bridge scans /usr/lib/jvm. So "no Java on PATH" is not "no Java".
- **To get the refusal I hid every JDK** (`unshare -m`, a tmpfs over /usr/lib/jvm, with the PATH
  trimmed). The console still names the converter as fine and says nothing about Java. The upload
  then gives: "No Java runtime was found (checked LODESTAR_JAVA, SF_JAVA, JAVA_HOME, PATH, a jre
  folder beside LODESTAR and the standard install folders); the .mpp converter needs Java 17 or
  newer. Install Java 17 or newer, or set LODESTAR_JAVA to its java program (no admin rights?
  extract a portable Java 17+ zip into a folder named jre beside LODESTAR), and keep the mpxj folder
  beside LODESTAR. Or load the schedule with none of this: in MS Project choose File > Save As > XML
  Format and load that .xml file, which needs nothing but Python."

## Screenshots (deviceScaleFactor 2, 1440 x 900 CSS px, unless said)
- probe/shots/launch-page.png — the launch page (full page)
- probe/shots/timeline-LTF-Text4-Flag13.png — the Timeline with the operator's mapping (stand-in XML)
- probe/shots/timeline-mpp-Text9-Flag7.png — the Timeline from the real .mpp (stand-in mapping; the tour's step 2 is over it)
- probe/shots/timeline-typed-date.png — a data date of 2025-03-14 set
- probe/shots/compare-page.png — Compare in the right roles; compare-reversed.png — before Swap; compare-roles-alert.png
- probe/shots/print-compare-sheet1-1.png — the printed first sheet of the Compare deck (the PDF rendered at 110 dpi)
- probe/shots/print-timeline-sheet1-1.png — the printed Timeline sheet; print-notloaded-sheet-1.png — the not-loaded sheet
- probe/shots/icon-LODESTAR-compass.png (the new icon) and icon-old-LODESTAR-star.png (the old one)
- probe/shots/hostile-list-year0026-iso.png — the list with year 0026 (WRONG item 2)
- probe/shots/datadate-typed-9999.png, datadate-typed-normal-{60,250,500}.png — WRONG item 1
- probe/shots/timeline-duration-extra.png, compare-duration-extra.png
(All under /tmp/claude-0/s/633146967856/scratchpad/build/probe/.)

# WHAT THE OPERATOR SHOULD TEST AND SEE
1. Unzip LODESTAR-2.5.0.zip into a NEW folder. Keep LODESTAR.pyz and the mpxj folder side by side.
   Then run `py -3 LODESTAR.pyz --shortcut`. The first line of the window must read
   **"LODESTAR 2.5.0 — One-Pager Studio"**. A later line must begin **"The .mpp converter is …\mpxj
   (MpxjToMspdi.class sha256 db634566a65ad7e1…), the converter this LODESTAR was built with."** The
   next one must begin **"A Desktop shortcut “LODESTAR” was created"**. (If you copy the new file
   over the old one WITHOUT `--shortcut`, the shortcut keeps the star.)
2. Look at the Desktop. The LODESTAR shortcut's picture should be a **compass**: a gold ring, an "N"
   at the top, and a red and white needle. It should not be the gold four-point star. (UNVERIFIED on
   Windows: Explorer may show the old picture until its icon cache refreshes.)
3. Open the page and drop your edited Large Test File.mpp. Choose **Swimlane (Text4)** and **Flag13**.
   The headline should read **"1 swimlanes, 0 milestones and 18 activities on one slide — 2024 to
   2025."** The DATA DATE box should show **02/07/2025**, and the text under the headline should say
   **"(the file's status date)"**. (That is what the same 18 rows gave here from XML; your .mpp is
   UNVERIFIED.)
4. Set a data date with the **calendar button** beside the date, or the slider. Do not type it digit
   by digit (step 5). The red line moves, and a button **"File's status date"** appears. Press it.
   You should see "Data date cleared — on this page the red line is drawn at the file's status date,
   2025-02-07; …".
5. Click into the date's month, type **03142025**, then press Tab. Write down the date the box
   shows. Here it showed **05/07/2025, not 03/14/2025** (WRONG item 1). Tell the lead what yours shows.
6. On Compare, load last month's file as PRIOR and this month's as CURRENT. Then load them the wrong
   way round. You should see **"The CURRENT schedule's status date (…) is earlier than the PRIOR's
   (…). … Swap if the roles are reversed."** Press **Swap**. The toast should say "Prior and current
   swapped. The data date is now the CURRENT schedule's status date, …" and the warning should go.
7. On Compare, press **Print**. Every sheet must have the purple CUI bar at the top AND the bottom,
   with one sheet per slide ("slide 1 of 2", "slide 2 of 2" for a two-slide deck). Press **Mark
   Unclassified** and print again: every bar should read "UNCLASSIFIED • NO CUI CONTROLS ASSERTED".
   Switch back to CUI.
8. Press Ctrl+P straight after the Compare page opens on a big file. You should get either every
   slide or ONE marked sheet that says "LODESTAR has not finished loading this deck's slides. Nothing
   of the deck was printed. …". You should never get slide 1 alone.
9. Download **PowerPoint, PDF and Excel** from each page. Quit, start LODESTAR again, and drop each
   file on **Restore a slide**. Each should land on its own page with the same headline. The toast
   should read "Restored the … slide from …: N item(s). No data date was set in the export: …
   Marking CUI applied to both pages."
10. Add the field **Duration**. Each bar's label should gain the words **"· Duration (d = 8 h) 154 d"**
    (the day's length in brackets). The table heading should read **"Duration (d = 8 h)"**. Check
    whether your slide count changes. Here it did not (1 and 2 slides stayed 1 and 2).
11. Rename the mpxj folder and start LODESTAR. The window should say "The .mpp converter was not
    found: there is no mpxj folder beside LODESTAR …". Dropping the .mpp should repeat that, and
    then offer the "File > Save As > XML Format" route.
12. Press **Quit** on the page. The page should say "LODESTAR has stopped.", and the window's last
    line should be "LODESTAR stopped.".

# ANYTHING THAT LOOKED WRONG

**1. PRODUCT (pre-existing; reachable on the operator's own step 3): typing a data date digit by digit
commits a date the person never typed.**
- The mechanism: the field `#lsToday` submits on every `change` (studio.js:511). Chromium fires
  `change` as soon as the field holds a complete date, which happens mid-typing. The answer then
  REPLACES the input element and focuses the new one at its first (month) segment. Measured: the
  element after the commit is not the same element, and activeElement is lsToday again. So every
  later digit lands in the month.
- Reproduction (Python 3.10 instance, Large Test File stand-in, data date 2025-02-07 not chosen):
  1. Focus the DATA DATE box.
  2. Type 03142025 (Playwright keyboard, en-US; at 60, 250 and 500 ms per key the result is the same).
  3. Six POSTs go to /today: 2025-03-07, 01-07, 04-07, 02-07, 02-07, 05-07.
  4. The data date ends as **2025-05-07, CHOSEN**, and the toast says "Data date set: 2025-05-07".
- Typing 12319999 (aiming at the bound) ends as 2025-09-09 chosen. It never reaches 9999, so the
  bound's refusal is never shown. An earlier mis-aimed run ended at **0999-03-19, chosen and drawn**
  (posts 0001-02-07 refused, then 2025-03-07, then 0999-03-19).
- The same was measured on main's released 2.4.0 archive (`git show origin/main:lodestar/LODESTAR.pyz`)
  and on session17's test build: typing 03142025 gives 2026-05-18. So it is NOT a 2.5 regression.
- The calendar picker and the slider were not driven (the picker is a native popup). One value set at
  once works.
- UNVERIFIED: by a human hand in headed Chrome or Edge on Windows. Headless Chromium's segment
  editing is the same engine, but this was not checked by hand. A fix is a src change (re-cut).

**2. PRODUCT (NUMBERS display, a typo-reachable input): a year of 0002-0099 is drawn with an m/d/yy
label that reads as 20yy, and the same typo reads two ways.**
- A list cell "0026-03-28" (or "Mar 28 0026") is read as year 26. Inside R4's bound it is drawn,
  and the slide spans 0026 to 2028. Yet the bar's start label is **"3/28/26"**, the scrubber caption
  is "3/1/26 – 3/31/28" and the takeaway says "— 26 to 2028". A reader sees 2026.
- "3/28/0026" is read as 2026 by `_year` (n < 100 → +2000) with NO word.
- The only line shown in each case is "finish before start — dates swapped". The month band becomes
  a 2,000-year hatch (shot hostile-list-year0026-iso.png).
- Reproduction: take the template from /export/xlsx/onepager-template, set E3 = "0026-03-28", and load
  it on Timeline.
- Probably pre-existing in the labels (m/d/yy since ADR-0545). R4 made years 0002-0099 drawable.
- I did NOT measure the released 2.4.0 on this input.

**3. TEXT (pre-existing): the stopped page names launchers the hand-over does not contain.** It says
"start it again the way you started it (LODESTAR.bat, LODESTAR.command, or sh lodestar.sh)".
lodestar_shell.py:381 holds the words. The zip holds only LODESTAR.pyz and mpxj/. The operator
starts with `py -3 LODESTAR.pyz` or the shortcut.

**4. NOTE: with no Java, nothing is said at start.** The console still says "The .mpp converter is …
the converter this LODESTAR was built with." The missing Java is named only when a .mpp is dropped.

**5. NOTE: the Compare restore toast names the two files in a different order depending on the
export.**
- PDF / PPTX say "from Large Test File2.mpp and Large Test File.mpp".
- XLSX says "from Large Test File.mpp and Large Test File2.mpp".
- In all three the restored roles are right (LTF → LTF2). No role is stated in the toast, so this is
  cosmetic.

**6. NOTE: the roles alert's punctuation.** "… The data date follows the CURRENT schedule — Swap if
the roles are reversed." A dash runs into a capitalised new sentence.

**7. NOTE: the hand-over has no README.** The README is in the repo's lodestar/. Its .lnk / Windows
steps are therefore not in the operator's hands unless they are sent separately.

**8. NOTE: the downloads are named unevenly.** Workbooks are "one-pager-list.xlsx" /
"one-pager-compare.xlsx", while the pptx and pdf are named after the slide title. A second export
of another schedule overwrites the first workbook's name in Downloads.

**Not reproduced / fine:**
- Every printed sheet was marked, and the not-loaded sheet behaved as ruled.
- 3.13 and 3.10 gave the same console text.
- All 6 restores were right.
- The duration labels are right against an independent XML oracle.
- No HTTP 500 was seen in any step.
- The "Stop" text in the toasts list was the hidden demo note (#lsDemoNote, not visible). It is not a
  message.

## Memory candidates (for the main session to decide)
- From this probe: the tracked Large Test File copies carry no Text4 / Flag13. A Text4 / Flag13 test
  needs the operator's own copy, or a stand-in made by adding those two fields on the 18 UIDs in
  session15/operator-probe/PROBE.md.
