# Marco — One-Pager Studio

*Marco is the new name of LODESTAR (since 3.0.0): the same program, and it opens everything LODESTAR
2.1 or later exported. A version number below 3 is a LODESTAR version.*

To put Marco on a computer: [INSTALL.md](INSTALL.md) (in the release zip: the Install Guide PDF).
To use it, task by task: [MANUAL.md](MANUAL.md) (in the release zip: the User Manual PDF).

**Created by David Politte.** Questions or issues: [david.j.politte@nasa.gov](mailto:david.j.politte@nasa.gov)

Marco turns a plain Excel list — or a Microsoft Project schedule, a `.mpp` file or its XML — into
a swimlane timeline on one slide (on a few slides when one cannot hold it), and a PowerPoint of the
same slides, built from native, editable shapes. It has two pages:

* **Timeline** — one list becomes one slide (a few, when it is long — see below): a band per swimlane (a light tint of its bar colour, White or Grey) with the swimlane's name
  set **whole** (never shortened — a long name wraps, and the name column widens when it must), a
  bar per activity with its name, its **start date at the bar's left end and its finish date at
  its right end** — beside the bar, or inside it where there is no room beside it (a bar with no
  room for its dates either way keeps both after its name; a schedule's task whose work stopped is
  drawn in pieces with a dotted line over each stop — *What changed in 2.9.0*) — a diamond per
  milestone labelled with its name and its date, a check beside what is complete, a month/year
  header and a red line at the **data date** — the schedule's own **status date** when the file
  has one (on Compare, the later of the two schedules' status dates, whichever slot holds it;
  the CURRENT's when only it has one), else your computer's date — unless
  you set one with the **data date** control above the slide (one setting for both pages; the date
  you set wins on both, the
  slide's caption and legend follow it, and the subtitle says both the data date and the day the
  slide was prepared when they differ). Drag its slider and the red line walks across the slide as
  you go; let go and the date is set. **File's status date** puts it back (**Computer's date** for
  a list or a schedule without one). On a schedule with a status date, to draw today's date, set
  it — with the slider, with the calendar button, or by typing it and pressing Enter or leaving
  the box (LODESTAR 2.6: a typed date is set once, when you are done) — and it then stays at that
  date and does not move on with the days.
* **Compare** — two lists (a PRIOR and a CURRENT) on one slide: what slipped, what pulled in, what
  is new and what was removed, every move in calendar days. Each item shows its own dates in the
  CURRENT list — a bar's at its two ends (both after its name where a date has no room at the
  bar), a diamond's after its name (a REMOVED item shows the dates it had in the PRIOR list); how
  far it moved is written in the **CHANGE SUMMARY** column beside
  its swimlane and in the **change log** (the DATA drawer and the Excel export) — never beside the
  item. Tasks are matched by their **Unique ID** (see *The Excel list* below), so the two lists
  need not be in the same order and a renamed task is still one item. **Swap prior and current**
  trades the two lists over. Unless you set a data date, the red line starts at the **later** of
  the two schedules' status dates, so a Swap leaves it where it was — it moves only where one list
  is a restored one whose export did not record its status date (then 2.5's rule stands: the
  CURRENT's). If the CURRENT schedule's status date is earlier than the PRIOR's, the page warns
  you, so you can Swap if the roles are reversed. On two schedules, each side's values are headed by its own
  file's name for the field — `Prior Stage (Text2)` beside `Current Phase (Text2)` — because
  Marco pairs a field by MS Project's field number, not by its name; the page lists each field
  you chose on both sides that the two files name differently, so you can check that both sides
  hold the same thing. A duration you choose to show is headed by the length of the day it is
  counted in — `Duration (d = 8 h)` — on the page, in the Excel export and on the slide.

On either page you can draw **logic links**: click an item on the slide and then another (first
the predecessor, then the successor), drag one item onto another, or pick the two in the **From**
and **To** lists of **Edit ▸ Logic links…**; choose the type (Finish-to-Start by default, or Start-to-Start,
Finish-to-Finish, Start-to-Finish) and add the link. Add as many pairs as you need (up to 200).
Only the links you add are drawn — on the page and in the PowerPoint export.

**Risks (optional).** Drop a risk register on the **Risks** slot of either page (**Data ▸ Risks…**) — one sheet: **A** the
swimlane, **B** the risk, **C** the potential impact in days (`30`, `30 d`, `6 wk`, `2 mo`; anything else
is kept as typed), **D** the probability — High, Medium or Low — and **E** the date of occurrence (with a
header row the columns may stand in any order; **Download the risk template** has them ready). Each risk
is drawn in its swimlane at its date as a **triangle** — red, amber or green by its probability, neutral
when the word could not be read — labelled RISK, its name, its date and its impact, so it is never taken
for a task or a milestone; it is never a link's end and never counted in the Compare summary. One register
serves both pages; **Clear risks** removes it.

**Restore a slide.** Every PowerPoint, Excel and PDF Marco exports carries the slide — its lists,
title, dates, the data date you set, marking, logic links and risks — and every slide of a deck. Drop any of them
on **Restore a slide** (**File ▸ Restore a slide…**, either page) and the slide comes back as it was exported, on the page it came
from; the logic links are
recreated, so nothing starts from scratch. **The marking can only go up:** a file marked CUI marks both
pages CUI, and a file marked Unclassified leaves a page marked CUI as it is. **A data date** comes back
only if you had set one: an Excel list exported without one is drawn at the computer's date of the day
you restore it. An export opened and re-saved by **PowerPoint** restores
(verified by the operator in PowerPoint on 2026-10-02). A PowerPoint re-saved by another program
restores only if that program kept the slide's record (the custom XML part) or the alt text on its
shapes — LibreOffice's export, measured in versions 24.2 and 26.2, kept the record in both; 24.2
dropped the alt text and 26.2 kept it. A slide
rebuilt from alt text alone brings back what its shapes carry — each row's swimlane, name, dates,
completion and Unique ID, and on a Compare slide the name and swimlane a renamed or moved task had —
but not the rows a date window left off the slide, the risk register or (on Compare) the PRIOR
list's Complete column, and the page says so. An export records the status date of each schedule
it was drawn from (LODESTAR 2.6: on the Timeline the list's, on Compare **each slot's own** — the
PRIOR's and the CURRENT's — each only where its file has one, and none when you set a data date):
after a restore the page starts at the same later date the export drew, and the warning that the
CURRENT status date is earlier than the PRIOR's shows again. An export made by LODESTAR 2.5 or
earlier recorded only the CURRENT's: restored, it draws as 2.5 drew it, and the warning cannot
show. A page whose status date the export did not record draws the computer's date and says so —
load the schedule itself to use its status date. A schedule's slide restores
with its bars shaded and split as the export recorded them. A file that holds no split task may come
from a version that never recorded where work stopped, and the page then says so: "This slide was
restored from a file that may not say where work stopped (LODESTAR 2.8.1 and earlier never recorded
it), so a solid bar may hide a stop. Load the schedule file to check." On Compare, where only the PRIOR
was restored from such a file, it says: "The prior dates on this slide were restored from a file that may
not say where work stopped, so a stop that looks new may not be. Load the prior schedule to check." A PDF
saved from the browser's **Print** dialog carries no slide data — use the **PDF** export. Exports
from LODESTAR 2.0 carry no record.

A file to restore is at most 20 MB, and Marco reads its record only within the bounds of a
sheet: a record nested more than 64 levels deep (deeper than any Marco record), rows numbered
past Excel's last row (1,048,576), a row wider than 16,384 cells, or rows that would make a sheet
of more than 20,000,000 cells are refused by name, and nothing on the page changes.

**Opening a 2.2 export in LODESTAR 2.1.** A slide whose list has the Unique ID column is recorded in
a newer format. LODESTAR 2.1 refuses such a PowerPoint or PDF by name ("the record is format 2;
this program reads format 1"), but it has no such check for the **Excel** export: 2.1 opens a 2.2
Excel export of a Unique-ID list as an **empty slide** ("0 item(s)"). Restore those files with
LODESTAR 2.2 or 2.4. A slide whose lists have no Unique ID
column is recorded exactly as 2.1 recorded it, and 2.1 restores it. LODESTAR 2.4 records a slide
in the same two formats, and 2.1 does with a 2.4 export what it does with a 2.2 export. LODESTAR
2.5 records an Excel list's slide in the same two formats too, and a schedule's slide in a third,
format 4: 2.1 refuses a schedule's PowerPoint or PDF by name ("the record is format 4; this program
reads format 1") and opens a schedule's Excel export as an empty slide.

**Opening a 2.2 export in LODESTAR 2.4, and a 2.4 export in LODESTAR 2.2.** The two versions write
the same record, so each restores the other's PowerPoint, Excel and PDF — the lists, title, dates,
data date, marking, logic links and risks. The record holds what the slide was made from, not how
it was drawn, so the program that restores a slide draws it its own way: in LODESTAR 2.4 a bar's
dates are set at its two ends, as described above, even when 2.2 exported the slide, and in
LODESTAR 2.2 every bar has one label — its name, then both dates — even when 2.4 exported it. A
list too long for one slide may leave a different number of rows off in the two versions.

**Opening a 2.5 export in LODESTAR 2.2 or 2.4.** An export of an Excel list carries the record 2.2
and 2.4 read, so both restore its PowerPoint, Excel and PDF, on either page, and draw the slide their
own way. A list that 2.5 drew on several slides comes back whole, but 2.2 and 2.4 draw it on one
slide and leave its last rows off, by name (in one list of 300 rows that 2.5 drew on 6 slides,
107 rows were drawn and 193 left off; how many depends on the list and the version). An export
of a schedule is in format 4, which neither reads: each refuses it by name ("the record is format 4; this program reads formats 1 and 2"). A schedule's PowerPoint
whose record is gone is rebuilt from its shapes, as any slide is; in the one tried, its one-day
tasks came back as milestones. (Measured on 2026-12-18 with the two latest 2.2 releases and with
2.4.)

The slide always fills the page: a short list gets large bars and text, a long one smaller. **A list
too long for one slide becomes a deck** (new in 2.5): when one slide could hold it only with text
smaller than 5 points — even with two items sharing a row, which 2.9 allows on long lists — Marco
draws it on the fewest slides that keep the text that size or larger —
every row drawn once, nothing left off. Each slide's subtitle ends
"slide 1 of 6", and so on; a swimlane that runs on to the next slide is named again there with
"(continued)". The page shows one slide at a time — step through them with ‹ and › under the slide
— and the PowerPoint, the PDF and **Print** carry every slide. **Nothing runs off a slide and nothing
is drawn over anything else**: a label that fits neither beside nor inside its bar goes on a line
of its own under it (a label that still carries both dates goes beside its bar or under it, never
inside it), a long title or subtitle steps down in size and wraps, and the red data-date line is
broken wherever it would cross a label or a date. A **date window** (**From** and **To** in **Format ▸
Date window…**; **Show all dates** clears it) leaves the items wholly outside it off the slide, the
DATA drawer and the Excel export's own list, and the page names each one. **Left off is not removed:** an
exported PowerPoint, PDF or Excel file still holds them, with their names and dates, and the page says so. Every link takes the shortest
square-cornered route from the predecessor to the successor and is drawn **behind** the bars,
diamonds, names and dates it passes — so every item stays readable — with its arrowhead and type
tag drawn on top. Adding a link never moves an item. A link whose two items stand on different
slides of a deck is not drawn: the page and the PowerPoint's speaker notes say which slide each
item is on.

### Working in the studio

Every change redraws the slide at once — no page reload. The date window and the timescale change when you
press their **Apply** button.

* **The menu bar** under the header (LODESTAR 2.8) holds everything that is not required to draw
  the slide: **File** (open a list or a schedule, add another schedule, load the example, restore a
  slide, clear, export PowerPoint / Excel / PDF, print, quit), **Edit** (undo, redo, add a task or
  milestone by hand and remove those, logic links, remove all links), **View** (the four views, full
  screen, the DATA table, the change history, the session log), **Format** (the title, the date
  window, the timescale, the swimlane background colour, the bar and milestone colour, the "added by hand" mark; on
  Compare "Pushed by / Why"), **Data** (Excel columns, risks; on
  Compare, swap and driving slack) and **Help** (the tour, the Show me demonstrations, the keyboard
  shortcuts, the handling & export-control notice). An entry that does not apply to the page or to
  what is loaded is not shown. An entry that needs typing or choosing opens a **pane** under the
  bar; **Esc** or its × closes it. Click a menu or press Enter on it; the arrow keys move in it and
  to the next menu, and Esc or a click elsewhere closes it.
* **The side panel** at the left holds only what is still required: the file (or the PRIOR and
  CURRENT files on Compare) and the example while nothing is drawn, and a schedule's swimlane field
  and include flag while they are not chosen. Once they are, it is gone and the slide takes the full
  width; the schedule's card is then in **Data ▸ Excel columns…**.
* **Undo / Redo** at the top (or Ctrl+Z / Ctrl+Shift+Z — ⌘ on a Mac) step back and forward through
  your last 60 changes; the **session log** (**View ▸ Session log…**) names each one.
* **Ctrl+K** (⌘K) opens the command palette: load a list, load the example, go to a page, export,
  print, show all dates, go back to the file's status date (or the computer's date), switch the
  marking, change the view —
  type a few letters and press Enter.
* **Tour** (**Help ▸ Tour**) walks you through the studio in seven steps, opening the menu or pane
  each step points at; **Show me** plays a short demonstration
  (drawing a link, dragging to link, moving the data date, narrowing the dates, comparing two
  lists) on a copy of your list — or on the example list when none is loaded — and changes
  nothing.
* **Load the example list** (or the example pair on Compare) to try it before you have a list.
* Above the slide: **DATA** shows the list the slide was drawn from — on Compare, the compared rows
  and the **change log** — **Excel** downloads it (the change log is a sheet of its own), and the
  full-screen button shows the slide on its own.
* **File ▸ Export PowerPoint**, **Excel** and **PDF** export the slides — each file carries the slide's
  record, so it can be dropped back on **Restore a slide**. **File ▸ Print every slide** prints each slide on a sheet of its own,
  between its two marking strips, on any paper and at any scale in Microsoft Edge or Google Chrome;
  another browser — or a browser with scripting switched off — prints ONE sheet with the marking and
  a note that it cannot mark every page. A page with nothing to print (the launch page, or no list
  loaded) prints ONE marked sheet that says so.
  A deck's slides reach the page a moment after the page itself, and the **Print** button waits
  for them. The browser's own Print (Ctrl+P), used before they arrive, prints ONE marked sheet that
  says the slides have not finished loading and that nothing of the deck was printed — wait a
  moment, or reload the page, and print again. If the page cannot get its slides, it asks again
  three times (about 1, 3 and 6 seconds after it opened) and once more on each press of **Print**;
  until an answer arrives every print is that one sheet. After the three tries only the **Print**
  button asks again: the browser's own Print keeps giving that one sheet until you press **Print**
  or reload the page. If Marco never answers at all, the **Print** button waits and prints
  nothing. Just before it prints, the page clears any text you have
  selected, so the print box does not offer "Selection only" (that option printed a sheet without
  the marking); text selected inside a slide-title box can still be selected after the print, and the
  box is not offered then either.
  With scripting switched off nothing can clear a selection: part of the page selected and printed
  with "Selection only" still comes out as one blank sheet without the marking (nothing of the
  slide is on it) — do not use that option. Measured in Chromium only, with Save as PDF: a
  printer's own margins, and Firefox and Safari, were not tried; on the smallest paper at the
  largest scale (A6 at 200 %) a very long Compare source line can cut the bottom strip, and the one
  sheet that says the slides have not loaded runs onto a second sheet on A6 from 140 % and on A5 at
  200 % — each part carries one marking strip, and nothing of the slides is on either.
* The view menu at the top switches between four views — **Bright**, **Dark**, **High contrast**
  and **Console**; the browser remembers your choice. A browser that has saved no choice opens in
  **Bright** (LODESTAR 2.6; it was Dark): one that already holds an earlier choice keeps it — pick
  Bright once from the menu.

With scripting switched off in the browser the studio still works as plain forms — load, title,
dates, data date, links, swap, undo/redo, marking and the exports — and the page reloads after
each one, showing the pane the form was in; a menu opens and closes by a click on its name, and a
pane by its menu entry (× hides it); the palette, the tour, the demonstrations, dragging and the
slider need scripting.

## What changed in 3.1.2

Nothing you can see, and no slide changes. What the program does with a request moved into a file of
its own, so that POLARIS² can serve the same pages (ADR-0611). You need not replace 3.1.1.

## What changed in 3.1.1

**Marco starts other programs only from folders your computer names in full.** No slide, date or number changes.

1. **At its start Marco cleans its own `PATH`**, the list of folders in which a computer looks for a program by its
   name. An entry that is not a full path (`.`, an empty entry, a folder such as `tools`) means "in the folder this
   was started from". A program put there under the right name could run in place of the real one: on a Mac when the
   browser opens, and on Linux when the Desktop shortcut is written. Those entries are now left out, for Marco and
   for everything it starts. Your computer's own `PATH` is not changed.
2. **The page still tells you** when it finds no Java and an entry of your `PATH` was passed over: it names the entry
   as you wrote it.
3. **If your `PATH` names no folder in full**, Marco looks in the system's own folders.

## What changed in 3.1.0

**A summary task's bar shows how much of it is done.** Up to 3.0.0 a summary had its % complete and no dark
part. No other bar, date or number changes.

1. **A summary in progress is dark from its start to the file's status date**, when no work before that date is left
   undone under it. If a task or a milestone under it should have been done and is not, the dark part ends on the
   day that undone work begins: the Start of a task that has not started, or the day on which the rest of a task
   in progress resumes. Work the schedule has moved past the status date is not undone before it. A finished
   summary is dark as a whole, one at 0 % not at all. "Under it" goes by the outline of the file; inactive tasks do
   not count.
2. **The number beside the bar is still the file's own % complete**, and the two can differ. The dark part ends at a
   date; the percent weighs the tasks under the summary by how long each one is. In the Large Test File the summary
   with Unique ID 6528 is 58 % complete and dark for 70 % of its length: all the work up to the status date is done,
   and the days that are left are busier than the days that are over.
3. **Nothing is guessed.** If the file has no status date, or does not say how far a task under the summary is done,
   there is no dark part, and the page names the bar under "Bars drawn without shading" and says why.
4. **The legend says "Shaded: work done"**, without "through the Stop date": a summary's dark part does not end there.
5. **It is in every export, and on Compare on the CURRENT bars.** *Hide % complete* takes it off with the rest. An
   export of 3.0.0 or older keeps its plain summaries when you restore it: load the schedule again to see them
   dark. LODESTAR 2.10.1 can restore an export of 3.1.0, and draws the dark part it finds there.

## What changed in 3.0.0

**The program is called Marco, and it has a face.** It was LODESTAR. No slide, date or number changes.

1. **Marco the robot is on the launch page.** As the page opens he taps the plan on his clipboard, then
   points at you: nine seconds, once. Then he breathes and blinks. Click him to see it again; the small **Pause**
   button under him stops all of his movement. If your computer asks for less motion, he stands still. He has the
   place of the small animation of a list that becomes a slide, and the button *Take a star fix* says **Show me the
   way**. The page shows once more even if you had told LODESTAR to go straight to
   the studio: tick the box again to pass it by. His head is the mark at the top left of every page, the browser tab's
   icon and the Desktop icon. He is on no slide, no export and no print.
2. **The files have new names:** `Marco.pyz`, `Marco.bat`, `Marco.command` and `marco.sh`, in a zip and a folder
   named Marco.
3. **Marco gets a Desktop shortcut of its own.** It never touches the LODESTAR one: that still starts the old
   program until you delete both. The small text window says so when it finds one.
4. **Old exports open, and LODESTAR opens the new ones.** Every PowerPoint, PDF and Excel file that LODESTAR
   2.1 or later exported can be restored in Marco. The other way too: a LODESTAR that could restore the slide
   from 2.10.1 can restore it from Marco. For that, the hidden marks a restore looks for keep the old name:
   the Excel file's sheet **LODESTAR**, and the words "LODESTAR slide:" and "LODESTAR item:" in a
   PowerPoint's alt text. Do not rename that sheet.
5. **The two settings for special set-ups** are `MARCO_JAVA` and `MARCO_MPXJ`. `LODESTAR_JAVA` and
   `LODESTAR_MPXJ` still work where the new ones are not set.

## What changed in 2.10.1

A small correction of what the program **says**. No slide, date or number changes: from the same list and the
same choices every export is, byte for byte, what 2.10.0 writes.

1. **The note of the date window tells the truth about a file.** It said that the tasks outside the window
   are left off the PowerPoint and the Excel export. They are off the slides and off the list, but every
   exported file still holds them, with their names and dates. The note now says that, on both pages.
   To keep a task from the person you send the file to, take it out of the list, or clear its include
   flag, load the file again, and export.
2. **The Restore box promises only what comes back.** A file marked Unclassified never takes the CUI
   marking off a page, and a data date comes back only if you had set one.
3. **The Windows starter starts only a Python that runs.** Windows ships a stand-in named `python.exe` that is no
   Python and only names the Microsoft Store. Until then LODESTAR handed itself to it, and nothing started.
   Now the small window says that no working Python was found, and what to do, step by step.

## What changed in 2.10.0

What the operator asked for from 2026-12-22 to 26. In plain words:

1. **You choose the rows above the swimlanes.** Until now they were always years over months. **Format ▸
   Timescale…** now gives up to three rows, as in MS Project.
   * **Top row, Middle row, Bottom row.** Each list has "Not shown", and every unit with the way it is
     written: years `2027` or `'27`, half years `1st Half` or `H1`, quarters `Qtr 1` or `Q1`, months
     `January`, `Jan` or `J`, weeks `Jan 3` or `1/3`, days `Mon 4` or `4`.
   * **Years run.** "January to December (calendar years)" or "October to September (fiscal years)". A
     fiscal year is named for the year it ends in: FY2027 ends September 30, 2027. It moves years, half
     years and quarters. Months, weeks and days always follow the calendar. A week starts on Sunday.
   * **Back to the usual timeline** gives you years over months again.
   * Set the lists in any order, then press **Apply**. Nothing is drawn before that. Enter in a list does the
     same. One Apply is one step for **Undo**.
   * The longest unit always goes on top, whichever list you picked it in. After Apply the lists show the rows
     as they stand.
   * The same unit twice, or no row at all, is refused. The box says why, nothing changes on the slide, and the
     lists keep what you chose, so that you can put one of them right.
   * While the lists show something the slide does not, the box says "These choices are not on the slide yet."
     They wait there while you change something else on the page. Going to the other page, or loading the page
     again, drops them; the browser's Back can bring them back. With scripting switched off the box cannot follow the lists. It says instead: "A choice in
     these lists is on the slide only after you press Apply."
   * The message after Apply names the rows the slide shows, and any row that did not fit.
2. **The Timeline and the Compare each keep their own rows**, as they keep their own date window.
   **Clear** drops them. Swapping PRIOR and CURRENT keeps them.
3. **Nothing in the swimlanes moves.** The new rows share the strip the two old ones had, so three rows are
   in small type (6 points, a full lower row 5.5). Every bar, name and date stays where it was.
4. **A row is written whole or it is not there.** Where the names of a row have no room, Marco writes them
   shorter (`Jan`, then `J`). Where the shortest has no room either, the row is left out. If no row has room,
   the usual timeline is drawn. The box says so under the row, and how long a slide may be for it with the rows
   you chose; the page says it too. Where only a year is missing above a row, the box says "Show Years above
   them". A narrower **date window** makes room for finer rows.
5. **The year is always there to read.** The top row carries it (`Q1 FY27`, `January 2027`), and a fiscal year
   always says FY. A two-digit year is used only when every year on the slide is 2000 to 2068. Where the red
   data-date line leaves no room for a name with its year, that one name is written without it: an `H1` between
   `H2 FY26` and `H2 FY27` can only be the first half of FY27. The same goes for a half year, a quarter or a month
   that the slide's edge cuts short: an `H1` just before `H2 FY25` can only be the first half of FY25.
6. **A day's number stands where the bars end.** Every bar ends at the start of its finish day. So the bar of a
   task that finishes on the 8th ends at the "8". A week's date stands just right of the line that starts it.
   The first day on the slide has no name where a long one (`Mon 4`) would stand over the swimlane names. The box
   says so.
7. **The PowerPoint, the PDF and Print carry the same rows.** The line at the foot of each PowerPoint slide and
   PDF page names them, for example "Timeline: fiscal years (October to September), quarters and months".
8. **A bar in progress says its % complete.** The number stands after the name (`Review the design 58%`), on
   tasks and on summaries, on the page, in the PowerPoint, the PDF and in print. It is the schedule file's own
   % complete. Marco works nothing out.
   * **It looks the same in every swimlane.** The number is a small tag: bold, dark on white, the same inside a bar and
     beside one. The finished part of a bar is one colour in every swimlane, almost black, with a thin white line where
     it ends. So a finished task's bar is almost black as a whole. Until 2.9.0 the finished part was a shade of each
     bar's own colour: darker in seven of the ten colours, lighter in Orange, Gold and Teal.
   * In the Dark, High contrast and Console views it is the other way round: the finished part is almost white, the line
     and the tag dark. Print always looks like Bright.
   * A name or a date that runs over the finished part changes colour there, so that you can read every letter.
   * A bar at 0 % and a finished bar have no number. A finished bar has its check. A milestone has none either.
   * On Compare the number is the CURRENT schedule's. A REMOVED task has none.
   * An Excel list has no % complete, and nor has a bar you added by hand, so they show no number.
   * The legend says **% The file's own % complete**, only on a slide that shows a number. Pointing at a bar on
     the page says it too.
9. **The number and the shading are two different things.** The shading ends at the task's Stop date, and it
   counts the time in which the work stood still. So the two can differ: in the Large Test File, the task with
   Unique ID 6997 is 51 % complete, and its bar is shaded 74 % of the way. A summary has the number and no
   shading (until 3.1.0, above), because the Stop date a file gives a summary is nearly always the earliest one among its tasks. It is
   not where the summary's work stands.
10. **You can hide the % complete.** **Format ▸ Hide % complete** takes the number, the shading and their two
    legend entries off the slide, and off its PowerPoint and PDF. A finished bar keeps its check, and a bar whose
    work stopped keeps its dotted line. **Show % complete** brings them back. The Timeline and the Compare each
    have their own switch. **Undo** takes it back; **Clear** and Swap leave it as it is.
    **The exported file still holds every % complete.** Hide changes what you see, not what the file knows. The
    PowerPoint and the PDF keep the percents in their hidden record, the Excel file in a sheet anyone can open
    ("Schedule (restore)"), so that **Restore a slide** can bring them back. The PowerPoint also keeps each one in
    the alt text of its bar. Anyone who has the file can read them. So do not use Hide to keep a percent from the
    person you send the file to.

About how long a slide can be for each row:

| Row | On the Timeline | On Compare |
|---|---|---|
| Years | `FY2027` 35 years, `FY27` 50 | `FY2027` 30 years, `FY27` 43 |
| Half years | `1st Half` 14 years, `H1` 45 | `1st Half` 12 years, `H1` 39 |
| Quarters | `Qtr 1` 11 years, `Q1` 21 | `Qtr 1` 9 years, `Q1` 18 |
| Months | `January` 2 years, `Jan` 5, `J` 10 | `January` 21 months, `Jan` 4 years, `J` 9 |
| Weeks | `Jan 3` 8 months, `1/3` 10 | `Jan 3` 7 months, `1/3` 8 |
| Days | `Mon 4` 38 days, `4` 96 | `Mon 4` 32 days, `4` 82 |

The table is for a usual chart width, with a longer unit in the row above; for days, with Months above. Long swimlane names leave the chart less
room. A row that is on top carries its year, so it needs more, and a row under it goes no further than the top row
does. The box gives the limit for your slide and the rows you chose.

**A slide with rows of its own, or with the % complete hidden, is saved as record format 9.** **Restore a slide**
brings both back, from a PowerPoint, an Excel file or a PDF, and says so. LODESTAR 2.9.0 and 2.8.1 refuse such a file
by name (2.9.0: "the record is format 9; this program reads formats 1, 2, 4, 5, 6, 7 and 8"). With the usual timeline and
the % complete shown, the record is the one 2.9.0 writes, and 2.9.0 opens it. It then draws the slide without the
numbers. An export of an older LODESTAR shows the numbers when 2.10 restores it.

## What changed in 2.9.0

What the operator asked for on 2026-12-22 and 23, the drawing of work stoppages included. In plain words:

1. **A swimlane reads like a waterfall.** Its tasks, milestones and risks run from top to bottom by
   **finish date**, the earliest first; two that finish on the same day go by start date. A milestone
   or a risk stands at its own date. On Compare the date used is the finish the item's label states
   (for a REMOVED item, the one it had in PRIOR). There is one item on a row. The order of the
   swimlanes and of the rows in the DATA drawer and the Excel export does not change.
2. **A long list may put two items on a row.** Only when one item a row would need more than one slide,
   or type smaller than 7 points, and only if that gains something: fewer slides or, where the type was
   under 7 points, the same number of slides with larger type. Each swimlane then reads as one waterfall with a second one to its right.
   One choice is made for the whole deck. **The waterfall takes more room than the old packing:** the
   same list can come out in smaller type, or on more slides, than in 2.8.1.
3. **A summary stands above its own tasks.** A summary task that your Flag marks is drawn directly above
   the first of its own flagged tasks in the same swimlane, even though it finishes later than they do.
   A summary with none of its tasks drawn there is placed like any other task. An Excel list has no
   summaries.
4. **A line rules off every swimlane.** A thin line runs between every two swimlanes, across the name
   column and the chart (on Compare, the CHANGE SUMMARY too): dark grey in Bright, in print, in the
   PowerPoint and in the PDF, a light one in the three dark views. Under the last swimlane it is drawn
   only when that swimlane is White. POLARIS²'s two One-Pager pages have it too. 2.8.1 drew a
   much fainter one: in the PowerPoint and the PDF for White swimlanes only, on the page under each.
5. **A task whose work stopped is drawn in pieces.** If a schedule's work records show that a task stood
   still for at least one whole working day of its calendar, its bar is drawn as separate pieces with a
   dotted grey line over each stop. A weekend or a night alone is not a stop.
   * The task's start and finish do not move. A stop too short to show on a slide's days is drawn one
     day wide, and a very short piece is widened so that it can be seen: to 3 points, like any short
     bar, or as far as the stop beside it has room.
   * **The finished part is shaded on the pieces**, up to the file's Stop date, as MS Project does. A bar
     whose work stopped before its Stop date had no shading from 2.5 to 2.8.1; it has it again. A piece
     that was over by the Stop date is shaded whole, even one day of a long task.
   * The legend says **Dotted: work stopped**, only on a slide that shows a stop. Pointing at a bar on
     the page lists the dates of each piece.
   * The PowerPoint keeps one shape for each task, so one click selects all its pieces.
   * A name or a date may stand in a stop, with the dots broken around it. A date window that lies
     wholly inside a stop shows the dotted line with the task's name and dates (a REMOVED task: its name
     and dates alone). Where a window opens on the very day the work resumed, the start date does not
     stand at that piece: the bar has one label with both dates.
   * On Compare, the current bar and the PRIOR outline are each drawn in their own pieces. A task whose
     stops changed while its dates did not reads **unchanged**: Compare compares dates.
   * If Marco cannot read a task's work records, the bar is drawn solid, with no shading, and the
     page names it, under "Work stops that could not be read" (a task not started) or "Bars drawn without
     shading" (any other). On Compare a PRIOR outline it could not read is drawn whole and named too,
     because a stop beside it may look new. After a restore the page still names each, without the reason.
   * Only schedules (`.mpp` or MS Project XML) have pieces. An Excel list never does.
6. **A slide with a split task is saved as record format 8.** That is so whenever any selected task of
   any schedule, on either side of Compare, has a split — even if a date window leaves it off the
   slide. LODESTAR 2.8.1 refuses such a PowerPoint, Excel or PDF by name ("the record is format 8; this
   program reads formats 1, 2, 4, 5, 6 and 7") rather than draw it wrong. What newly travels in an
   export is the dates of each selected split task's pieces and its finished part, which Unique ID's
   summary stands over a task, and the Unique IDs of the tasks whose work records could not be read; no
   name that was not in the export already, and nothing of a task you did not select. A record holds at most 5,000 pieces of work; an
   export of more is refused by name. The Excel export gains the sheets "Work pieces (restore)",
   "Summaries (restore)" and "Work not read (restore)", each where there is something to put in it.
   Without a split, the format is the one 2.8.1 would use.

**Opening a 2.x export in LODESTAR 2.9.** Every export from LODESTAR 2.1 or later restores. It is drawn in the new order,
with the new line, so it can take more slides or smaller type than it did. An export from 2.8.1 or
earlier does not record where work stopped, so its bars are solid; a restored schedule slide says so
(above), and loading the schedule file draws the splits. A Compare restored from such a file, then
given a schedule on one side only, can show a solid outline or bar beside a broken one; the page says
that the restored side may hide a stop. Load both schedule files to compare. **Opening a 2.9 export in 2.8.1:** a slide with
a split is refused (item 6). One without a split opens, and 2.8.1 draws it in its own order.

## What changed in 2.8.1

A small build of what the operator asked for while testing 2.8.0. In plain words:

1. **A swimlane can have a White or a Grey background.** **Format ▸ Swimlane background colour…**
   lists each swimlane with one choice: the light tint of its bar colour (as before), White or Grey. It covers
   the whole swimlane — the chart, the block behind its name and, on Compare, its CHANGE SUMMARY box — on
   the screen, in the PowerPoint, in the PDF and in print. The bars, the milestones and the coloured
   edge do not change: their colour is the entry beside it, now called **Format ▸ Bar and milestone
   colour…** (it was *Swimlane colours…*). Each has its own reset. A thin line separates two White swimlanes. In the Dark, High
   contrast and Console views White is the slide's own dark ground and Grey a faint step above it.
2. **Compare can say on the slide what pushed each slipped task.** **Format ▸ Show "Pushed by / Why"**: each
   slipped line in the CHANGE SUMMARY then ends with the Unique IDs that pushed it — `pushed by UID 22, 23`
   — or the reason, on the screen, in the PowerPoint and in the PDF. It is off until you switch it on. A
   box gives the whole reason where there is room and a few words of it where there is not; on a busy
   slide more changes move into "+N more in the change log", and N is always exact. The DATA drawer
   and the Excel export have the two columns either way. Only Unique IDs are written, never a
   predecessor's name.
3. **The marking switch stays in view in a narrow window**, with Undo, Redo and Quit, down to 360 pixels.
4. **A slide that uses either option is saved as record format 7**, which LODESTAR 2.8.0 refuses by name.
   Without them every export is byte for byte what 2.8.0 writes, but for the program's version.

## What changed in 2.8.0

The third of three builds of the operator's requests of 2026-12-18 — the interface. In plain words:

1. **You can add a task or a milestone by hand.** **Edit ▸ Add task or milestone…** asks for a name, a
   kind, its dates and a swimlane — one on the slide, or a new one, which is drawn last — and the slide
   is laid out again. A hand item belongs to no schedule: it has no Unique ID, and the **Schedule**
   column of the DATA drawer and the Excel export reads "Added by hand". It stays when you change the
   fields, the dates or the schedules; **Clear**, or a new list in place of the old one, removes it. At
   most 50, on the Timeline only.
2. **The "added by hand" mark can be shown or hidden.** A hand item is drawn with a dashed outline,
   named in the legend, and the source line counts it ("7 items (1 added by hand)"). **Format** has the
   switch: off, the slide, the PowerPoint and the PDF say nothing of it. The DATA drawer, the Excel
   export and the record inside every export always say which items were added by hand, so a restored
   slide never takes one for schedule data.
3. **You can choose each swimlane's colour** from ten named colours (**Format ▸ Swimlane colours…**, since 2.8.1 *Bar and milestone colour…*). The
   choice follows the swimlane's name, on both pages.
4. **The slide on the screen has the PowerPoint's colours.** Until 2.7 the screen drew six colours of its
   own, so the second swimlane was teal on the screen and orange in the PowerPoint. The colours
   of the bars and milestones in the exports did not change. The Dark, High contrast and Console
   views draw a lighter shade of the same colour where the export's own would be too dark to see.
5. **A swimlane's colour carries across the chart.** Its band behind the bars is more than twice as
   strong as in 2.7 (16 % of the colour; it was 7 %), and the block behind its name is stronger too
   (28 %), on the screen, in the PowerPoint and in the PDF. On the screen each bar and milestone has
   a thin outline, as it has in the exports.
6. **A title bar with menus** — File, Edit, View, Format, Data, Help. Only what is still required
   stays beside the slide; once it is chosen, the slide takes the full width. The marking switch, the
   data date, Undo and Redo are never inside a menu.
7. **A slide with hand items or chosen colours is saved as record format 6**, which LODESTAR 2.7 refuses
   by name. Without either, the Excel export and the record are byte for byte what 2.7 writes, and the
   PowerPoint and the PDF differ from 2.7's only in the two strengths of item 5.

## What changed in 2.7.0

The second of three builds of the operator's requests of 2026-12-18 — numbers and data. In plain words:

1. **Compare names what pushed each slipped task.** For every task whose finish moved later, the DATA
   drawer, the Excel export and the change log end with two columns: **Pushed by (Unique ID)** and
   **Why**.
   * "Pushed by" lists the immediate predecessors in the CURRENT file that drive the task (the least
     relationship slack, under one working day) and whose controlling end moved later since the PRIOR
     file — finish for finish-to-start and finish-to-finish links, start for start-to-start and
     start-to-finish. Ties are all listed. A task's leveling delay is counted, in its own format, as
     MS Project places a leveled task.
   * A task that had started by the PRIOR file can be pushed only through a finish-to-finish or
     start-to-finish link: its start is history.
   * When no predecessor qualifies, **Why** gives a named reason, never a guess: its own duration or
     progress, a constraint that holds it, a leveling delay that grew, out of sequence, no
     predecessor, an inactive task, a lag or a time of day the program cannot measure, or a summary
     task.
   * Only Unique IDs leave the program: a predecessor's name is not written. The slide and the PDF say
     it only since 2.8.1, and only when you switch it on. A Compare restored from a Marco file cannot show these columns; it says
     the two schedule files are needed again.
2. **A Timeline can be drawn from several schedules.** Load one, choose its swimlane and include
   fields, then **Add another schedule** (up to 6). Every file uses the same two fields; a file that
   lacks one is refused, by name. A task keeps its file: the same Unique ID in two files is two
   tasks, the **Schedule** column of the DATA drawer and the Excel export names each row's file, and
   the slide's and PDF's source line names every file. Same-named swimlanes share one band. The red
   line is drawn at the latest status date of the files — or at the computer's date when one file
   records none, and the page says so. Remove a schedule and the others keep their links; remove down
   to one and the page is that file's own Timeline. A Timeline of several schedules is saved in its
   exports as record format 5, which LODESTAR 2.6 refuses by name; a one-file Timeline still writes
   format 4, byte for byte. Compare stays one PRIOR against one CURRENT.
3. **Fields you add go to the Excel export only.** "Add an Excel column" (up to 6) adds a field as a
   column to the Excel export and the DATA drawer; it no longer appears on a bar label of the slide,
   the PDF or the preview.
4. **A bar drawn without shading says why.** An in-progress task whose file records no Stop date — or
   a Stop date that is not after its Start, which MS Project can write — is named under "Bars drawn
   without shading".
5. **Two-digit years read the same in every spelling.** 00–68 are 2000–2068 and 69–99 are 1969–1999,
   so `3/1/75` is 1975 (2.6 read 2075). A year written with four digits is never given a century, and
   a date outside 2000–2068 is labelled with four digits (`3/1/2075`), so every label reads back as
   itself. A list row with a year before 1000 is kept, and the page names it.

## What changed in 2.6.0

The first of three builds of the operator's requests of 2026-12-18 — the quick fixes. In plain words:

1. **Each task is named once in a swimlane's CHANGE SUMMARY box, and its start comes before its
   finish.** With several changed tasks the worst slip heads the list as its own line —
   `worst slip: Boots 2: start +3 cal d, finish +48 cal d` — and is not listed again below; a
   swimlane with one changed task shows that task's line alone, with no "worst slip" in front of
   it (a box where nothing slipped still says "no slip"). A task's start move now comes before its
   finish move everywhere it is written: the box, the change log in the DATA drawer and in the
   Excel export, and the hover text on the slide.
2. **The CUI marking at the top and bottom of every PowerPoint slide and PDF page is 9-point** (it
   was 6). The bottom one stands 1 pt higher so the larger words stay on the page.
3. **Marco opens in the Bright view.** A choice you have saved still wins.
4. **Compare's red line starts at the later of the two status dates.** It no longer follows the
   CURRENT schedule alone: with a PRIOR dated after the CURRENT the line is drawn at the PRIOR's
   date, and the page says whose it is. A date you set still wins on both pages, and the computer's
   date is used when neither file has one. Swap no longer moves the line (above).
5. **A data date you type is set once**, when you press Enter or leave the box — not on every
   digit — so 03142025 sets 03/14/2025. The calendar button and the slider set it at once, as
   before.
6. **When the date range starts earlier than the data, every swimlane band keeps one colour
   across the page** — the year shading stops at the month/year header and no longer shows
   through the lanes.
7. **Every table of tasks ends with the file it came from.** The Timeline's items table gets a
   **Schedule** column (and an empty **Unique ID** column for a list without Unique IDs); Compare's
   compared items and change log get **Prior schedule** and **Current schedule** (empty on the
   side where the task is not). They are in the Excel export and the DATA drawer, added at the
   right-hand end so every older column keeps its letter, and they hold the file's name, not a
   project title inside it. Nothing is added to bar labels or slides. A 2.6 Excel export restores
   as before.

## What you need

**Python 3.10 or newer**, and no internet. If the computer does not have it, install it from
python.org (on Windows the per-user install needs no administrator rights). That is all an Excel
list or an MS Project XML file needs.

A native **`.mpp`** needs two things more:

* **Java 17 or newer.** Set `MARCO_JAVA` (or `SF_JAVA`) to a Java program or its folder and
  Marco uses that one and no other. Otherwise it uses the first Java 17 or newer it finds in
  `JAVA_HOME`, on your `PATH`, in a folder named `jre` beside `Marco.pyz` (a portable Java
  unpacked there), then in the usual install folders — each only where it is written as a full
  path.
* **The `mpxj` folder** — Marco's converter, the folder with `classes` and `lib` in it — kept
  beside `Marco.pyz` (or named by `MARCO_MPXJ`). In this repository it is `tools/mpxj`.

Without them a `.mpp` is refused, and the page says what is missing and what to do. Or skip both:
in MS Project choose **File > Save As > XML Format** and load that `.xml` file instead.

## Start it

Keep all the files of this folder together — and the `mpxj` folder with them, for a `.mpp`.

* **Windows** — double-click **`Marco.bat`** (or double-click `Marco.pyz` itself if Python is
  set up to open `.pyz` files).
* **macOS** — double-click **`Marco.command`**. The first time, macOS may refuse to open a file
  from another computer: right-click it and choose *Open*, or, where that is not offered, allow it
  under System Settings → Privacy & Security.
* **Linux** — run `sh marco.sh` (or `python3 Marco.pyz`).

A small window opens and your browser shows Marco's launch page — press **Show me the way** (it ends on
a welcome panel that opens either page), or skip straight to the studio (tick *Go straight to the
studio next time* and it will). **Leave the small
window open while you work.** To stop, press **Quit** on the page, or close the window.

### The Desktop shortcut

The first time it runs, Marco puts a shortcut named **Marco**, with the robot's head as its icon, on your
Desktop — double-click it to start Marco from then on. It is written once: delete it and it stays
deleted (start Marco with `--shortcut` to make it again; `--no-shortcut` never makes one). It
carries nothing but the path to `Marco.pyz` and the Python that made it, so keep the folder where
it is (move it and make the shortcut again). On Windows it is a `.lnk` that runs the Python launcher
`py` where there is one; on macOS a `Marco.app` that opens with no window of its own — stop it
with **Quit** on the page; on Linux a `Marco.desktop` entry (a desktop that asks you to *allow
launching* the first time is being careful, not broken). The icon and a one-line record live in
Marco's own folder under your user profile (`%LOCALAPPDATA%\Marco`, `~/Library/Application
Support/Marco`, `~/.local/share/marco`), never beside the archive.

*Once* is once for each place `Marco.pyz` is kept. A Marco started from another folder — a
newer version kept beside the old one, say — makes the shortcut again, pointing at itself, even if
you had deleted it; with two such folders the shortcut points at whichever was started last. A newer
`Marco.pyz` put in the old one's place writes nothing: the shortcut you have still points there,
and a deleted one stays deleted (measured on Linux with LODESTAR 2.2, 2.4 and 2.5).

**If LODESTAR is on this computer too.** Its shortcut is named **LODESTAR**, keeps its compass (or ✦ star)
and still starts LODESTAR. Marco makes a second one and leaves the first alone; when it finds one, the
small window says so. Delete the old folder and the old shortcut when you no longer need them.

## The Excel list

One sheet, one row per item, with the header row in row 1:

| Column | Holds |
| --- | --- |
| **A** | the swimlane name |
| **B** | the task's **Unique ID** — the number or code that stays with the task from one list to the next (the schedule's own Unique ID). Row 1's heading for this column — **Unique ID**, UID, ID, Task ID or Activity ID — is what tells Marco the column is there |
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
swimlane"*, and how far its start and finish moved, in calendar days, with both dates. A row with no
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

An Excel list is at most 20 MB. A row dated outside 0002-01-01 … 9998-12-31 (the dates a slide can
draw) is skipped, and the page names it; so is a risk register row.

## A schedule (.mpp or MS Project XML)

Either page also takes a schedule: a native **`.mpp`** or its **MS Project XML** (`.xml`) — drop it
where a list goes (on Compare, in either slot). You choose its swimlane field from its Text fields
(Text1 to Text30) and the flag that marks the tasks to draw from its Flag fields (Flag1 to Flag20),
and you may add up to 6 more fields to show beside each task. The slide draws those tasks with the
start and finish dates the schedule stores — a diamond for a task the file marks as a milestone, a
check beside a task at 100 % complete — and shades the part of a task's bar done through its Stop
date, to whole days (the whole bar once the task is complete). A summary's bar is shaded to the file's status date, or
to the first day work under it was left undone ("What changed in 3.1.0"). A bar in progress, a
summary's too, has the file's own % complete after its name. Both look the same in every swimlane ("What changed in
2.10.0", items 8 to 10). A task whose work
stopped is drawn in pieces ("What changed in 2.9.0", item 5). A task is known
by its **Unique ID**, and Compare matches two schedules by it: a schedule has no header to set up.

**Driving slack.** With a `.mpp` in both slots of Compare, set a target task (**Data ▸ Driving
slack…**) to see each task's
driving slack: how far it can slip before it pushes the target task to the right. Driving slack is
shown in working days to two decimals, rounded half away from zero, and never as −0.00 — the same
figure as POLARIS²'s Path Analysis grid (ADR-0554). Against SSI's own trace log (3,181 rows in eleven
committed reference runs) it agrees on 3,163; at 11 exact half-hundredths SSI rounds the other way
(−6.125 d: −6.12 in SSI, −6.13 here), and 7 rows differ in the minutes themselves.

**The converter.** Marco converts a `.mpp` only with the converter it was built with. Before each
conversion it checks the 25 files Java loads from the `mpxj` folder, byte for byte; a converter that
differs — another program's copy, one rebuilt with `tools/mpxj/setup.sh`, or a folder missing one of
its files — is not run, and the page names it. The page
and the console name the converter that read your file. `SF_MPXJ_HOME`, POLARIS²'s own setting, is
read by Marco too: pointed at any converter but Marco's own, it makes Marco refuse every
`.mpp`, even with a good `mpxj` folder beside it — leave it unset for Marco. What Marco does
not check: Java options set in your environment (`JAVA_TOOL_OPTIONS`, `JDK_JAVA_OPTIONS`,
`_JAVA_OPTIONS`) — it checks the converter's files, not what such an option tells Java to load; and
on Windows, who can change the converter folder (keep it, and Marco, in a folder of your own).
On Linux an `mpxj` folder that another user of the computer can change is refused by name, and
Marco looks no further (macOS follows the same rule; it was not tried there). The converter was measured on files saved by MS Project 2010 or
later only.

**What a schedule may be.** At most 64 MB — the file you drop and, for a `.mpp`, the XML it converts
to — with at most 200,000 tasks and 5,000,000 XML elements. An MS Project XML file is read as UTF-8
only, as MS Project writes it: a file whose bytes are not UTF-8, or that declares another encoding,
is refused by name — save it as XML again from MS Project. A schedule holding a date outside
0002-01-01 … 9998-12-31 is refused. A refused file is not loaded, and the page says why.

## Your data stays on this computer

Marco runs entirely on your own computer. It never connects to the internet, and it has **no AI**
of any kind. It serves its pages at the address `127.0.0.1`, which only this computer can reach —
but on this computer, not only your browser can reach them: while Marco runs, any other program
here, or another person signed in to this computer, can read the page and every download, load a
file of its own, change the slide and its marking, and stop Marco. A web page from another site
cannot: Marco refuses a form sent from another site (in a current browser — see *Limits*).

Your browser has features of its own that can send what a page shows, or what you type, to the
internet — translation, writing help, and search or assistant side panels, for example. Marco's
pages ask the browser not to translate them, and switch off autocomplete, spell-check and writing
suggestions in their text boxes; whether Microsoft Edge and Google Chrome honour that on Marco's
pages has not been checked. Turn such features off for Marco, or open it in a private window.

The lists and schedules you load are kept in memory while Marco runs; they are gone when it stops.
A `.mpp` is the one exception: to convert it, Marco writes a copy of it, and the XML it converts
to, into a private folder in your temporary folder (only your account can open it), and removes that
folder as soon as the conversion ends — and on **Quit**, Ctrl+C or a closed terminal window while
one runs. A Marco stopped outright (a forced kill or a power cut — and, we expect, its console
window closed on Windows, which was not tried there) cannot remove it and says nothing; the next
Marco you start removes any such folder older than 5 minutes. A folder that could not be removed is named on the page after
**Quit** and in the small window.

The pages, every PowerPoint and PDF, and the Excel downloads' printed header and footer carry the
CUI marking by default — switch it with the button at the top when your list is not CUI, and all of them follow.
In the PowerPoint and the PDF the marking at the top and bottom of every slide and page is set in
**9-point** bold type (LODESTAR 2.6; it was 6 point).

## Limits of 2.10

New in 2.10:

* **Months do not fit a slide of more than about 10 years**, and days one of more than about three months. The box
  and the page say so. Nothing is squeezed in without a name.
* **A name of the top row can be missing, for one of two causes, or both.** Half years and quarters under it then have
  no name there either.
  * **The red data-date line:** not even the name without its year has room next to the line. With half
    years or quarters on top this is rare. With weeks on top it happens when the data date is a Sunday, or soon after
    one. With days on top the data date's own day never has a name.
  * **The slide's edge:** it cuts a half year, a quarter or a month so short that not even `H1`, `Q1` or `J` has room.
    For example, a slide of eleven years that ends in April shows only one month of the last fiscal half year. A date window
    that starts and ends with a whole period leaves no such piece.
  * **Both at once, rarely:** the edge leaves room for the short name, but the red line has taken the year from the
    name beside it. Nothing would then say which year the short name belongs to, so it is left out. For example,
    months on a slide from April 16, 2024 to November 28, 2025, with the data date on May 14, 2024: May stands
    without its year, and April has no name.

  The box and the page say so each time. A year or a week that the edge cuts can also stand without a name; for those
  nothing is said.
* **In the PowerPoint and the PDF the lines of the timeline stop at the swimlanes**, as before. On the page they run
  through them.
* **The schedule file's own fiscal year and first day of the week are not read.** You choose the fiscal year; weeks
  start on Sunday.
* **LODESTAR 2.5 to 2.8.0 can drop the rows without a word**, only from a 2.10 PowerPoint that has lost its hidden
  record. With the record they refuse the file by name. The same goes for a hidden % complete, but
  nothing shows: they draw no number, and such a deck has lost its shading.
* **The % complete can make a crowded slide's type smaller.** The number is part of the name and takes room. On the
  operator's own pair in a two-month window the names go from 14 to about 11 points. On a crowded slide a swimlane can
  also take one more row, or a bar can go to the next slide. No date moves, and no list tried so far needs more slides
  for it. Hide % complete gives the larger type back.
* **In the PowerPoint and the PDF a letter has one colour**, so the thin white line is left out where a name or a date
  crosses or touches it. In the PowerPoint a name with letters whose width Marco does not know (Arabic, Chinese,
  an emoji) is white as a whole when it stands inside a bar with a finished part.
* **In the PowerPoint the number's tag is a text highlight.** In a program that does not draw highlights a number that
  stands on the finished part cannot be seen.
* **A PowerPoint of several schedules that has lost its hidden record comes back as a plain list**, as before, and a
  plain list has no % complete.
* **Not offered:** thirds of a month, hours, week numbers, a fiscal year that starts in another month.

Known since 2.9:

* **Work stops are read from the schedule's work records.** Two cases have not been compared with what
  MS Project itself draws: a task whose work pauses only over nights and weekends, and a task whose
  Stop date lies inside a stop. Check a task you rely on against MS Project.
* **On a crowded slide a short stop is a small notch**, not a long dotted line, and a widened short
  piece can look a little longer than its days.
* **A stop is drawn from the start of the last day worked**, because every bar on the slide ends at the
  start of its finish day. In a short date window you can see it: that day lies under the dots, and a
  stop of one day looks two days wide. The dates shown when you point at the bar, and those in the
  Excel export, are the file's own.
* **A link between two items on different slides is not drawn**; the page and the speaker notes name it.
  A waterfall can make a list longer, so there can be more of these.
* **A slide rebuilt from a PowerPoint that has lost its hidden record** draws a split task as one solid
  bar ("Where work stopped was in the record this deck has lost, so a split task comes back as one
  solid bar."), no longer keeps a summary above its own tasks, and does not name a bar whose work
  records could not be read.
* **A date edited by hand in the "Work pieces (restore)" sheet**, still in order and inside its task's
  dates, is taken as written, like a date edited in any restore sheet.
* **After a restore the page can doubt a stop that the file does record.** When one schedule of a 2.9
  export has a stop and another has none (the two sides of Compare, or a Timeline of several
  schedules), the page says that the file "may not say where work stopped". That file does say it, and
  nothing is drawn wrong.
* **A very long list takes about twice as long to draw as in 2.8.1**, because Marco tries it with one
  item a row and with two. On one test computer 1,415 tasks took 11 seconds (2.8.1: 7) and 2,829 took 22
  (12). A list of 300 took under two seconds.

Known since 2.8:

* **Hand items are on the Timeline only**, and one cannot be edited: remove it and add it again.
  Swimlanes cannot be put in another order; a new one is drawn last.
* **LODESTAR 2.7 can drop hand items without a word** — only from a 2.8 PowerPoint that has lost its
  hidden record (some programs remove it when they save). With the record, 2.7 refuses the file by
  name; 2.8 brings the items back either way.
* **A slide title with an invisible control character can still break the PowerPoint** (it could in
  2.7). A hand item's name with one is refused.
* **LODESTAR 2.8.0 can drop a background and the "Pushed by / Why" switch without a word** — only from a
  2.8.1 PowerPoint that has lost its hidden record. With the record, 2.8.0 refuses the file by name.
* **A Compare restored from an export cannot show "Pushed by / Why"** until both schedule files are
  loaded again: the export carries the switch, not the answers. The page and the Excel export's Notes
  say so.
* **On a busy Compare slide the CHANGE SUMMARY's type is small** (down to 3.2 points, as before), and with
  "Pushed by / Why" on more swimlanes reach it. The change log has every line.
* **On Grey, a Gold PRIOR outline is paler against the swimlane** than on its own tint. White is better than either.
  (Until 2.9.0 so was the finished part of a Gold, Orange or Teal bar.)
* **In the Dark, High contrast and Console views Grey is faint**: a stronger one would hide bars.
* **A slide of hand items alone names them as its source** ("Source: Added by hand"), even with the
  mark switched off: it has no file to name.
* **The light edge around a label shows more** against the stronger band than it did in 2.7.
* **On Compare, a dashed PRIOR outline that lies wholly under its CURRENT bar is hard to see**, as in the
  PowerPoint and the PDF. The arrow and the CHANGE SUMMARY still say the move.
* **A single item reads "1 items"** in the source line of the slide and the exports, as it always has.
* **Gold is the lightest of the ten colours on a white slide** (about 3.2 to 1 against white; the others are
  above 4 to 1). Pick another for a swimlane that has to stand out.
* **With scripting switched off, a menu stays open** over the pane it opened until you click its name
  again.
* **The menus and panes were tried in headless Chromium** and by the operator on Windows; Firefox
  and Safari were not tried.

Known since 2.7:

* **What pushed each task has no independent check yet.** Its per-link arithmetic matches SSI's
  own numbers, and an independent re-computation agrees task for task on 12 schedule pairs, but the
  rule itself has not been compared with MS Project's Task Path. Check a few tasks there before you
  rely on it.
* **24-hour calendars.** On a calendar with one working block, Marco cannot measure working time
  between midnight and the project's start time of day, so a link, constraint or start there is
  "not traced" rather than guessed; on an unusual one-block calendar whose block does not start at
  the project's start time, a constraint can still be misjudged. The "one working day" threshold
  is the project calendar's day.
* **A Timeline holds at most 6 schedules**, and Compare compares one file with one other.

Known, and left for a later version:

* **A data date typed in the box was measured in one browser only.** The fix for typing it digit
  by digit (a typed date is set once, on Enter or when you leave the box) was tried in a headless
  Chromium: typed as 03142025 into a box that showed 12/18/2026 it set 03/14/2025 once, where
  2.5 set 05/18/2026. In that browser the first Tab after the year stays inside the box (on its
  calendar button) and the second leaves it; Microsoft Edge and Google Chrome on Windows were not
  tried. Check the date the box shows before you export or print. A pick from the calendar
  button and the slider set the date at once, as before.
* **The DATA drawer shows the Unique ID column only when the list has one**, while the Excel
  export always has the column (empty for a list without Unique IDs).
* **A two-line footer of very long file names sits close to the bottom marking.** With two file
  names of 255 characters the footer is set small on two lines and its second line stands 0.25 pt
  clear of the 9-point marking in the PDF (0.75 pt in the PowerPoint, drawn by another program) —
  measured, nothing overlaps. A footer of three lines (it takes a word longer than a 255-character file name) already
  touched the 6-point strip in 2.5 and would touch the 9-point one.
* **The preview's lanes are not drawn exactly as the PDF draws them.** The year's shading no longer
  runs under the lanes, so each lane is one colour across the page; but the 2-pt gaps between
  lanes show the slide's ground where the PDF shows the year's shade, and the month and year lines
  show through the lanes in the preview (the PDF's opaque lanes cover them).
* **Not every table has the Unique ID and Schedule columns.** The tables that list tasks do (the
  Timeline's items, Compare's compared items and change log, in the DATA drawer and the Excel
  export). The per-swimlane summary, the risks and the logic-links sheets, and POLARIS²'s own
  page tables, have no Schedule column (the Excel export POLARIS² offers does).
* **A year before 1000 in a list is kept as written** (0026 is the year 26, labelled `3/28/0026`),
  and the page names the row — such a year is almost always a typo for 2026.
* **Use a current Microsoft Edge or Google Chrome.** Marco knows a form sent from another site by
  the headers a current browser adds to it. A very old browser (Internet Explorer, or Firefox before
  version 70) does not add them, so there a page from another site could switch the marking. (Not
  tried in such a browser.)
* **A very long risk name is slow.** A risk named in 16,000 characters took about 5 seconds to draw,
  and one at Excel's limit of 32,767 characters about 20 seconds (2.4 was slow too).
* **A count of one can read as a plural** — "1 swimlanes".
* **After restoring a Compare slide**, the sentence that names its two files names them in a
  different order by kind of file — PRIOR first from an Excel export, CURRENT first from a
  PowerPoint or PDF. Which list is PRIOR and which is CURRENT is restored right.
* **A file changed by hand can come back with less than it held, without a word:** a date window
  that cannot be read is dropped (all dates are shown), and a data date written as a number rather
  than as text is dropped (the page draws the status date or the computer's date). A risk impact
  written with 400 digits answers "Marco hit an unexpected error."; what you had loaded stays.
* **Two Marcos that share one temporary folder** (two computers using one network folder, say)
  must keep their clocks within 5 minutes of each other: one whose clock runs ahead can remove a
  `.mpp` copy the other is still converting.
* **Not in 2.10:** a finish-variance column (Finish minus a date field you pick, in working days, as MS
  Project's Finish Variance). The operator asked for it on 2026-12-04 and put it off on 2026-12-05; it
  is not one of the requests of 2026-12-18, and it gets a build of its own.

---

Marco is built from the same modules as the One-Pager pages of POLARIS², so both draw the same
slide from the same list. Its fonts (IBM Plex Sans and Mono, Space Grotesk) and icons (Lucide) are
carried inside the program under their own open licences — nothing is fetched. Version 3.1.2.
