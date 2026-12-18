# LODESTAR — One-Pager Studio

**Created by David Politte.** Questions or issues: [david.j.politte@nasa.gov](mailto:david.j.politte@nasa.gov)

LODESTAR turns a plain Excel list into a one-slide swimlane timeline — and a PowerPoint of the same
slide, built from native, editable shapes. It has two pages:

* **Timeline** — one list becomes one slide: a tinted band per swimlane with the swimlane's name
  set **whole** (never shortened — a long name wraps, and the name column widens when it must), a
  bar per activity with its name, its **start date at the bar's left end and its finish date at
  its right end** — beside the bar, or inside it where there is no room beside it (a bar with no
  room for its dates either way keeps both after its name) — a diamond per
  milestone labelled with its name and its date, a check beside what is complete, a month/year
  header and a red line at the **data date** — the schedule's own **status date** when the file
  has one (on Compare, the CURRENT schedule's), else your computer's date — unless
  you set one with the **data date** control above the slide (one setting for both pages; the date
  you set wins on both, the
  slide's caption and legend follow it, and the subtitle says both the data date and the day the
  slide was prepared when they differ). Drag its slider and the red line walks across the slide as
  you go; let go and the date is set. **File's status date** puts it back (**Computer's date** for
  a list or a schedule without one). On a schedule with a status date, to draw today's date, type
  it: it then stays at that date and does not move on with the days.
* **Compare** — two lists (a PRIOR and a CURRENT) on one slide: what slipped, what pulled in, what
  is new and what was removed, every move in calendar days. Each item shows its own dates in the
  CURRENT list — a bar's at its two ends (both after its name where a date has no room at the
  bar), a diamond's after its name (a REMOVED item shows the dates it had in the PRIOR list); how
  far it moved is written in the **CHANGE SUMMARY** column beside
  its swimlane and in the **change log** (the DATA drawer and the Excel export) — never beside the
  item. Tasks are matched by their **Unique ID** (see *The Excel list* below), so the two lists
  need not be in the same order and a renamed task is still one item. **Swap prior and current**
  trades the two lists over — and, unless you set a data date, whose status date the red line
  starts at. If the
  CURRENT schedule's status date is earlier than the PRIOR's, the page warns you, so you can
  Swap if the roles are reversed.

On either page you can draw **logic links**: click an item on the slide and then another (first
the predecessor, then the successor), drag one item onto another, or pick the two in the **From**
and **To** lists beside the slide; choose the type (Finish-to-Start by default, or Start-to-Start,
Finish-to-Finish, Start-to-Finish) and add the link. Add as many pairs as you need (up to 200).
Only the links you add are drawn — on the page and in the PowerPoint export.

**Risks (optional).** Drop a risk register on the **Risks** slot of either page — one sheet: **A** the
swimlane, **B** the risk, **C** the potential impact in days (`30`, `30 d`, `6 wk`, `2 mo`; anything else
is kept as typed), **D** the probability — High, Medium or Low — and **E** the date of occurrence (with a
header row the columns may stand in any order; **Download the risk template** has them ready). Each risk
is drawn in its swimlane at its date as a **triangle** — red, amber or green by its probability, neutral
when the word could not be read — labelled RISK, its name, its date and its impact, so it is never taken
for a task or a milestone; it is never a link's end and never counted in the Compare summary. One register
serves both pages; **Clear risks** removes it.

**Restore a slide.** Every PowerPoint, Excel and PDF LODESTAR exports carries the slide — its lists,
title, dates, data date, marking, logic links and risks. Drop any of them on **Restore a slide** (either
page) and the slide comes back as it was exported, on the page it came from; the logic links are
recreated, so nothing starts from scratch. An export opened and re-saved by **PowerPoint** restores
(verified by the operator in PowerPoint on 2026-10-02). A PowerPoint re-saved by another program
restores only if that program kept the slide's record (the custom XML part) or the alt text on its
shapes — LibreOffice's export, measured in versions 24.2 and 26.2, kept the record in both; 24.2
dropped the alt text and 26.2 kept it. A slide
rebuilt from alt text alone brings back what its shapes carry — each row's swimlane, name, dates,
completion and Unique ID, and on a Compare slide the name and swimlane a renamed or moved task had —
but not the rows the slide left off, the risk register or (on Compare) the PRIOR list's Complete
column, and the page says so. An export records only the status date its slide draws (the
schedule's on the Timeline, the CURRENT schedule's on Compare, and none when you set a data date),
never the PRIOR's: after a restore the warning that the CURRENT status date is earlier than the
PRIOR's cannot show, and a page whose status date the export did not record draws the computer's
date and says so — load the schedule itself to use its status date. A PDF saved from the browser's **Print** dialog carries no slide
data — use the **PDF** export. Exports from LODESTAR 2.0 carry no record.

**Opening a 2.2 export in LODESTAR 2.1.** A slide whose list has the Unique ID column is recorded in
a newer format. LODESTAR 2.1 refuses such a PowerPoint or PDF by name ("the record is format 2;
this program reads format 1"), but it has no such check for the **Excel** export: 2.1 opens a 2.2
Excel export of a Unique-ID list as an **empty slide** ("0 item(s)"). Restore those files with
LODESTAR 2.2 or 2.4. A slide whose lists have no Unique ID
column is recorded exactly as 2.1 recorded it, and 2.1 restores it. LODESTAR 2.4 records a slide
in the same two formats, and 2.1 does with a 2.4 export what it does with a 2.2 export.

**Opening a 2.2 export in LODESTAR 2.4, and a 2.4 export in LODESTAR 2.2.** The two versions write
the same record, so each restores the other's PowerPoint, Excel and PDF — the lists, title, dates,
data date, marking, logic links and risks. The record holds what the slide was made from, not how
it was drawn, so the program that restores a slide draws it its own way: in LODESTAR 2.4 a bar's
dates are set at its two ends, as described above, even when 2.2 exported the slide, and in
LODESTAR 2.2 every bar has one label — its name, then both dates — even when 2.4 exported it. A
list too long for one slide may leave a different number of rows off in the two versions.

The slide always fills the page: a short list gets large bars and text, a long one smaller, and it
is never split onto a second slide. **Nothing runs off the slide and nothing is drawn over anything
else**: a label that fits neither beside nor inside its bar goes on a line of its own under it (a
label that still carries both dates goes beside its bar or under it, never inside it), a
long title or subtitle steps down in size and wraps, and the red data-date line is broken wherever
it would cross a label or a date. A list too long for one slide even at the smallest size leaves its **last
rows off the slide, by name**: the slide's subtitle counts them, the page lists them, the
PowerPoint names them in its speaker notes and the PDF on a page after the slide — and every row
stays in the DATA drawer, the Excel export and the slide's record. Split such a list into two
one-pagers to draw every row. Every link takes the shortest square-cornered route from the
predecessor to the successor and is drawn **behind** the bars, diamonds, names and dates it passes — so
every item stays readable — with its arrowhead and type tag drawn on top. Adding a link never
moves an item.

### Working in the studio

Every change redraws the slide at once — no page reload.

* **Undo / Redo** at the top (or Ctrl+Z / Ctrl+Shift+Z — ⌘ on a Mac) step back and forward through
  your last 60 changes; the **session log** in the side panel names each one.
* **Ctrl+K** (⌘K) opens the command palette: load a list, load the example, go to a page, export,
  print, show all dates, go back to the file's status date (or the computer's date), switch the
  marking, change the view —
  type a few letters and press Enter.
* **Tour** walks you through the studio in seven steps; **Show me** plays a short demonstration
  (drawing a link, dragging to link, moving the data date, narrowing the dates, comparing two
  lists) on a copy of your list — or on the example list when none is loaded — and changes
  nothing.
* **Load the example list** (or the example pair on Compare) to try it before you have a list.
* Above the slide: **DATA** shows the list the slide was drawn from — on Compare, the compared rows
  and the **change log** — **Excel** downloads it (the change log is a sheet of its own), and the
  full-screen button shows the slide on its own.
* **PowerPoint**, **Excel** and **PDF** export the slide — each file carries the slide's record, so
  it can be dropped back on **Restore a slide**. **Print** prints each slide on a sheet of its own,
  between its two marking strips, on any paper and at any scale in Microsoft Edge or Google Chrome;
  another browser — or a browser with scripting switched off — prints ONE sheet with the marking and
  a note that it cannot mark every page. Just before it prints, the page clears any text you have
  selected, so the print box does not offer "Selection only" (that option printed a sheet without
  the marking); text selected inside a slide-title box can still be selected after the print, and the
  box is not offered then either.
  With scripting switched off nothing can clear a selection: part of the page selected and printed
  with "Selection only" still comes out as one blank sheet without the marking (nothing of the
  slide is on it) — do not use that option. Measured in Chromium only, with Save as PDF: a
  printer's own margins, and Firefox and Safari, were not tried; on the smallest paper at the
  largest scale (A6 at 200 %) a very long Compare source line can cut the bottom strip.
* The view menu at the top switches between four views — **Dark**, **Bright**, **High contrast**
  and **Console**; the browser remembers your choice.

With scripting switched off in the browser the studio still works as plain forms — load, title,
dates, data date, links, swap, undo/redo, marking and the exports — and the page reloads after
each one; the palette, the tour, the demonstrations, dragging and the slider need scripting.

## What you need

**Python 3.10 or newer** — nothing else, and no internet. If the computer does not have it, install
it from python.org (on Windows the per-user install needs no administrator rights).

## Start it

Keep all the files of this folder together.

* **Windows** — double-click **`LODESTAR.bat`** (or double-click `LODESTAR.pyz` itself if Python is
  set up to open `.pyz` files).
* **macOS** — double-click **`LODESTAR.command`**. The first time, macOS may refuse to open a file
  from another computer: right-click it and choose *Open*, or, where that is not offered, allow it
  under System Settings → Privacy & Security.
* **Linux** — run `sh lodestar.sh` (or `python3 LODESTAR.pyz`).

A small window opens and your browser shows LODESTAR's launch page — take a star fix (it ends on
a welcome panel that opens either page), or skip straight to the studio (tick *Go straight to the
studio next time* and it will). **Leave the small
window open while you work.** To stop, press **Quit** on the page, or close the window.

### The Desktop shortcut

The first time it runs, LODESTAR puts a shortcut named **LODESTAR**, with its own compass icon, on your
Desktop — double-click it to start LODESTAR from then on. It is written once: delete it and it stays
deleted (start LODESTAR with `--shortcut` to make it again; `--no-shortcut` never makes one). It
carries nothing but the path to `LODESTAR.pyz` and the Python that made it, so keep the folder where
it is (move it and make the shortcut again). On Windows it is a `.lnk` that runs the Python launcher
`py` where there is one; on macOS a `LODESTAR.app` that opens with no window of its own — stop it
with **Quit** on the page; on Linux a `LODESTAR.desktop` entry (a desktop that asks you to *allow
launching* the first time is being careful, not broken). The icon and a one-line record live in
LODESTAR's own folder under your user profile (`%LOCALAPPDATA%\LODESTAR`, `~/Library/Application
Support/LODESTAR`, `~/.local/share/lodestar`), never beside the archive.

*Once* is once for each place `LODESTAR.pyz` is kept. A LODESTAR started from another folder — a
newer version kept beside the old one, say — makes the shortcut again, pointing at itself, even if
you had deleted it; with two such folders the shortcut points at whichever was started last. A newer
`LODESTAR.pyz` put in the old one's place writes nothing: the shortcut you have still points there,
and a deleted one stays deleted (measured on Linux with LODESTAR 2.2 and 2.4).

**The compass icon (LODESTAR 2.5).** Up to 2.4 the icon was a gold ✦ star; from 2.5 it is a
nautical compass, kept under a new file name (`LODESTAR-compass.ico` / `.icns` / `.png`): a path no
desktop has seen the star under, so that an icon cache should hold no old picture for it (this has
not been verified on Windows or macOS). A shortcut an older
LODESTAR made gets the compass when 2.5 rewrites it: on its first run from a new folder, or — when
2.5 replaces the old `LODESTAR.pyz` in the same folder, which writes nothing (above) — by starting it
once with `--shortcut` (`py -3 LODESTAR.pyz --shortcut` on Windows). The star's old icon file is left
where it was.

## The Excel list

One sheet, one row per item, with the header row in row 1:

| Column | Holds |
| --- | --- |
| **A** | the swimlane name |
| **B** | the task's **Unique ID** — the number or code that stays with the task from one list to the next (the schedule's own Unique ID). Row 1's heading for this column — **Unique ID**, UID, ID, Task ID or Activity ID — is what tells LODESTAR the column is there |
| **C** | the task or milestone name. Head this column **Task** (the template does), or with any word that does not say dates: under a Unique ID heading in column B, a column C whose heading contains Start, Begin, Date, Finish, End, Due, Deadline, When, ECD, ETA, Planned, Plan, Forecast, Actual, Baseline or Target is read as the START column of a list without Unique IDs — and when such a list then reads as nothing, the page names that heading |
| **D** | the **start** date |
| **E** | the **finish** date |
| **F** | complete — a status word: Complete, Completed, Done, Finished, Closed, Yes, X, TRUE, a check mark (✓ ✔ ☑ ✅) or 100% stored as text draws a check. A number is not read as complete (Excel keeps a typed 100% as the number 1); the page names that cell |

A row whose start and finish are the same day — or that has only one date — is a **milestone**
(except a lone month such as Jan 2027, drawn across the whole month); any other row is an
**activity**. Blank rows between swimlanes are fine. Each page offers **Download the template**,
which has the header row and six example rows.

**How Compare matches the two lists.** When both lists have the Unique ID column, a task is matched
by its **Unique ID** — whatever row it sits on, whatever it is called and whatever swimlane it is
under now. The slide draws it once, under its **current** name and in its **current** swimlane, and
the change is written in the change log: *renamed (was "the old name")*, *swimlane was "the old
swimlane"*, and how far its finish and start moved, in calendar days, with both dates. A row with no
Unique ID — or whose Unique ID is on two different rows of one list, which the page names — is
matched by its swimlane and name instead, and two rows that each carry their own Unique ID are never
matched by name. Logic links follow a task by its Unique ID too, so a link survives a rename.

**Lists without the Unique ID column are still read**, exactly as before: A swimlane, B name, C
start, D finish, E complete. Two such lists are matched by swimlane and name, so a rename or a
swimlane move reads as one REMOVED and one NEW. Workbooks in the older layout (one date or a range
such as `04/20/2027 - 06/20/2027`, then the status) are still read too. The page says when it read
the older layout, shows on the list's card whether the list carries Unique IDs, and the slide names
the column the status was read from — and if a sheet has Unique IDs in column B but no header row,
it says to add the header (or download the template) rather than guess.

## Your data stays on this computer

LODESTAR runs entirely on your own computer. It serves its pages only to this computer's own browser
(address `127.0.0.1`), it never connects to the internet, and it has **no AI** of any kind. The
lists you load live only in memory while LODESTAR runs; they are gone when it stops. The pages,
every PowerPoint and PDF, and the Excel downloads' printed header and footer carry the CUI marking
by default — switch it with the button at the top when your list is not CUI, and all of them follow.

---

LODESTAR is built from the same modules as the One-Pager pages of POLARIS², so both draw the same
slide from the same list. Its fonts (IBM Plex Sans and Mono, Space Grotesk) and icons (Lucide) are
carried inside the program under their own open licences — nothing is fetched. Version 2.4.0.
