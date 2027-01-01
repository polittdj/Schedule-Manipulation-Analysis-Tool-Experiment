# Marco 3.1.2: User Manual

## 1. What Marco is

Marco draws a one-page timeline from an Excel list or a Microsoft Project schedule. It writes the same slide as a PowerPoint made of real, editable shapes. It has two pages:

- **Timeline**: one list or schedule becomes one slide. Each swimlane is a band, each task a bar, each milestone a diamond.
- **Compare**: a PRIOR and a CURRENT list or schedule on one slide. You see what slipped, what was pulled in, what is new and what was removed.

Marco runs in your browser, but only on your own computer. It never connects to the internet and it has no AI. To put it on a computer, see the Install Guide.

In this manual **File ▸ Export PowerPoint** means: open the **File** menu and choose **Export PowerPoint**. The menus show only what applies: an entry you cannot find yet appears once a list or a schedule is loaded.

The pictures show the shipped example list and a made-up project, the *Riverside Library*.

## 2. A five-minute start

1. Start Marco with its Desktop shortcut. Leave the small text window open while you work.
2. The first page opens, and Marco, the robot, taps his clipboard and then points at you. (Click him to see it again. The small **Pause** button under him stops all of his movement.) Press **Skip to the studio**. Tick **Go straight to the studio next time** if you want to pass that page by.
3. Press **Load the example list**. The slide is drawn. A short tour starts; press Esc to close it. It is always there under **Help ▸ Tour**.
4. Drag the round handle of the **DATA DATE** slider. The red line walks across the slide.
5. Choose **Format ▸ Title…**. Press Ctrl+A to select the old title, type yours and press Enter.
6. Choose **File ▸ Export PowerPoint**. The file is in your downloads.
7. Press **Compare** at the top, then **Load the example pair**, to see the other page.
8. Press **Quit** at the top right when you are done.

![The first page](manual/launch.png)

![The File menu](manual/menu.png)

If you would rather type than look for a menu, press Ctrl+K. This finds the most used commands: load, export, print, restore, the views, the marking, the timescale and the colours. Type a few letters, read the line it offers, and press Enter. Not every menu entry is there: the title, the DATA table and Hide % complete, for example, are only in the menus.

![The Timeline page with the example list](manual/page.png)

Your page starts with purple strips and the button **Mark Unclassified**, because Marco starts as CUI. The pictures in this manual are marked Unclassified. Chapter 17 explains the marking.

The page from top to bottom: the marking strip; the two pages, the search box, Undo and Redo, the view, the marking button and **Quit**; the six menus; a few counts; the **DATA DATE** control; and the slide. The four small buttons over the slide start a demonstration, open the DATA table, export to Excel, and show the slide on the full screen. The version is at the bottom right, above the marking strip.

## 3. Your list in Excel

Use one sheet, with the headings in row 1 and one row for each task or milestone. **Download the template** gives you this layout with six example rows.

| Column | Holds | Example |
|---|---|---|
| A | The swimlane | Flight Manifests |
| B | The task's Unique ID | 101 |
| C | The task or milestone | Boots 1 |
| D | The start date | 6/27/2027 |
| E | The finish date | 6/27/2027 |
| F | Complete: a word, or empty | Complete |

To load it, drop the file anywhere on the Timeline page, or choose **File ▸ Open a list or a schedule…** and press **Choose a file**.

- **Milestone or bar?** A row whose start and finish are the same day, or that has only one date, is a milestone. Every other row is a bar. A lone month such as `Jan 2027` is drawn across the whole month.
- **Unique ID.** This is the number or code that stays with a task from one list to the next. Compare uses it to recognize a task that was renamed or moved. The heading of column B must say **Unique ID**, UID, ID, Task ID or Activity ID; that is how Marco knows the column is there. Head column C with **Task** or **Activity**: a heading with a date word in it, such as *Planned task* or *Finish item*, is taken for a date column, and then the list cannot be read. A list without that column is still read: A swimlane, B name, C start, D finish, E complete.
- **Complete.** `Complete`, `Completed`, `Done`, `Finished`, `Closed`, `Yes`, `X`, `TRUE` or a check mark draws a check. A number does not: Excel stores a typed 100% as the number 1. The page names such a cell.
- **Swimlanes** stand in the order in which they first appear in the list. Blank rows are fine.
- **Excel layout**, the choice beside the file button, can stay on *Detect the layout*. It also finds the older layout: one date column, with a date or a range such as `04/20/2027 - 06/20/2027`, and then the status. Choose a layout yourself only if your list was read in the wrong one.

Marco never drops a row in silence. Rows it could not read are listed under the slide with the reason. An Excel file can be up to 20 MB.

## 4. A schedule from MS Project

Load a schedule in the same way: a `.mpp` file, or the XML that MS Project writes with **File > Save As > XML Format**. A `.mpp` needs Java on the computer; an XML file does not. A schedule can be up to 64 MB.

A schedule needs two choices before anything is drawn. They are in the panel at the right of the page.

![The two choices a schedule needs](manual/fields.png)

1. **Swimlane field**: the Text field that names each task's swimlane (Text1 to Text30).
2. **Include flag**: the Flag field that marks the tasks to draw (Flag1 to Flag20).

Marco shows each field by the name it has in your schedule. If the one you need is not in the list, the file does not use it: fill it in MS Project, save, and load the file again.

The slide then shows every flagged task with the start and finish the schedule stores. Marco calculates no dates. A flagged task without a swimlane is left out, and the page says so. A flagged summary task stands directly above the first of its own tasks in the swimlane.

**Change the choice later** in **Data ▸ Excel columns…**. The same box has **Add an Excel column**: up to six more fields, such as the duration. They go to the Excel export and the DATA table, not to the slide.

**Next month's file.** Load it over the old one. It keeps your two fields, the date window, the timeline rows, the links and the colours.

**Several schedules on one Timeline.** Choose **File ▸ Add another schedule…**, up to six in all. Every file uses the same two fields. Swimlanes with the same name share one band. A task keeps its file: the DATA table and the Excel export have a **Schedule** column. **Remove** beside a file takes it off again.

## 5. Reading the Timeline

![A Timeline drawn from a schedule](manual/timeline.png)

- **A bar** has its start date at the left end and its finish date at the right end. Where there is no room, a date stands inside the bar, or both dates follow the name.
- **A diamond** is a milestone, with its name and date.
- **A check** marks what is complete.
- **The red dashed line** is the data date.
- **Inside a swimlane** the items run from top to bottom by finish date, the earliest first. A summary task is the exception: it stands above the first of its own tasks. On a long list two items may share a row. Then read the left run from top to bottom first, and the right run after it.
- **The legend** at the foot explains only what this slide shows.

The slide fills the page: a short list gets large type, a long one smaller type. When a list is too long for one readable slide, Marco makes several slides. Step through them with ‹ and › under the slide, or with the left and right arrow keys. The PowerPoint, the PDF and Print carry them all. A swimlane that runs on is named again with "(continued)".

Point at a bar to see its dates in full. **View ▸ DATA table** opens the rows behind the slide, and **View ▸ Full screen** shows the slide alone.

## 6. Compare two lists or two schedules

1. Press **Compare** at the top.
2. Drop last month's file on **PRIOR** and this month's on **CURRENT**, or press **Choose** in each slot. The page never guesses which is which.
3. For schedules, choose the swimlane field and the include flag of the first one. The second file starts from the same two.

![A Compare slide](manual/compare.png)

- **Solid** is where the task is now, with its current dates.
- **A dashed outline** is where it was.
- **An arrow** runs from the old finish to the new one: to the right for a slip, to the left for a pull-in.
- **NEW** and **REMOVED** are written beside the item. A removed item shows the dates it had.
- **CHANGE SUMMARY**, at the right, counts the changes in each swimlane and lists them, the worst slip first. Every move is in calendar days.

![One swimlane of the picture above, enlarged: a slip, a pull-in, and what the summary says](manual/compare-lane.png)

**Slipped** and **pulled in** go by the finish date alone. *Shelving and furniture* starts 28 days later but finishes 7 days earlier: it counts as pulled in. A task whose start moved and whose finish did not is counted as **start moved**.

**How tasks are matched.** Tasks are matched by their Unique ID when both files have them. A task with a new name or a new swimlane is then still one task. If one of two Excel lists has no Unique ID column, Marco matches everything by swimlane and name. It does the same for a single row that has no ID, or an ID that stands on another row too. There a renamed or moved task reads as one removed and one new. *How the lists were matched*, under the slide, says which way was used.

**The change log** has every change in full: what moved, from which date to which, and for schedules what pushed it (chapter 16). Open it with **View ▸ DATA table**, or find it as a sheet of its own in the Excel export. When a summary box is full, it says "+N more in the change log".

**Wrong way round?** **Data ▸ Swap PRIOR and CURRENT** trades the two. If the CURRENT schedule has the earlier status date, the page warns you.

To change a file later, choose **File ▸ Open the PRIOR and CURRENT…**. **File ▸ Clear both** empties both slots.

## 7. The data date and the date window

### The data date

The red line starts at the schedule's own status date. For an Excel list, or a schedule without a status date, it starts at your computer's date. On Compare it starts at the later of the two status dates.

To set another date, drag the slider, use the calendar button, or type the date and press Enter. Check the date that the box shows before you export. One data date serves both pages.

Once you have set a date, a button appears at the right of the slider: **File's status date** puts the line back. For a list the button is called **Computer's date**. A date that you set stays until you put it back. It does not move on with the days, and a new file does not change it.

### The date window

**Format ▸ Date window…** shows only a part of the time: fill in **From** and **To** and press **Apply dates**. A task that lies wholly outside the window is not drawn, and it is left out of the DATA table and of the list in the Excel export. The page names each one, and so does the Excel sheet *Notes*. On Compare the change log keeps every task that changed. A bar that crosses the edge is cut there, but keeps its true dates. **Show all dates**, in the same box, ends it. The Timeline and the Compare each keep their own window.

> **Left off is not removed.** The exported files still hold the tasks outside the window, with their names and dates: the Excel file on the open sheets whose names end in "(restore)", the PowerPoint and the PDF in a record inside the file. The note on the page says so too. To keep a task from the person you send the file to, delete its row or clear its include flag, load the file again, and export.

## 8. The timeline rows and fiscal years

The usual timeline has years over months. **Format ▸ Timescale…** gives you up to three rows of your choice.

![The Timescale box](manual/timescale-box.png)

1. Choose the **Top row**, the **Middle row** and the **Bottom row**. Each can be years, half years, quarters, months, weeks or days, in the spelling the list shows, or **Not shown**.
2. Choose how the **Years run**: *January to December (calendar years)* or *October to September (fiscal years)*. A fiscal year has the name of the year it ends in: FY2027 ends September 30, 2027. This moves years, half years and quarters. Months, weeks and days always follow the calendar.
3. Press **Apply**. Nothing is drawn before that.

![Fiscal years, quarters and months](manual/timescale-rows.png)

- The longest unit always goes on top, whichever list you used.
- Each unit can stand in one row only. If you choose it twice, or no row at all, the box says why and nothing changes.
- Weeks start on Sunday.
- A row whose names have no room is left out, and the box says how long the slide may be for it. A narrower date window makes room for weeks and days.
- **Back to the usual timeline** gives you years over months again.

About how much time a slide can show in each unit, in its shortest spelling: years 50 years, half years 45, quarters 21, months 10, weeks 10 months, days 3 months. The Compare slide holds a little less.

## 9. % complete, the finished part and Hide

For a schedule, a bar in progress shows two different things:

- **The number** after the name, such as **70%**, is the file's own % complete. Marco works nothing out.
- **The dark part** of the bar is the finished part. On a task it ends at the task's Stop date in the file.

**A summary task** has both too. Its dark part runs from its start to the file's status date when no work before that date is left undone under it. If a task or a milestone under it should have been done by then and is not, the dark part ends earlier: on the day that undone work begins. Work that the schedule has moved past the status date does not count as undone.

The two can differ. The dark part ends at a date, and it counts time in which the work stood still. The percent of a summary weighs the tasks under it by how long each one is. So a summary that is 58 % complete can be dark for 70 % of its length: everything planned so far is done, and the days that are left are busier than the days that are over.

![Two summaries in one swimlane: Reading room is dark up to the red line; Story garden stops earlier, where Plant the trees, left undone, begins](manual/summary.png)

If a summary in progress has no dark part, the note *Bars drawn without shading* under the slide says why. For example, the file has no status date, or it does not say how far a task under the summary is done. One case goes unsaid: a done part of less than half a day is too short to draw.

A task at 0 % shows no number. A finished task is dark as a whole and has a check. An Excel list has no % complete. On Compare the number is the CURRENT schedule's.

**To hide both**, choose **Format ▸ Hide % complete**. The number and the dark part leave the slide, the PowerPoint and the PDF. Finished tasks keep their check. **Format ▸ Show % complete** brings them back. The Timeline and the Compare each have their own switch.

> **Hidden is not removed.** The exported files still hold every percent, so that Marco can show them again after a restore. Anyone who has the file can read them: in the Excel file on an open sheet, *Schedule (restore)*; in the PowerPoint in the alt text of each bar; in the PDF in an attached file. Do not use Hide to keep a percent from the person you send the file to.

## 10. Work that stopped

When the schedule's work records show that a task stood still for at least one whole working day, its bar is drawn in pieces with a dotted line over each stop. *Dig and pour the foundations* in chapter 5 is one. The task's start and finish stay the same. Point at the bar to see the dates of each piece.

A weekend is not a stop. A very short stop is drawn a little wider, so that you can see it. An Excel list never has pieces.

If Marco cannot read a task's work records, it draws the bar whole and names the task under the slide.

## 11. Colours and backgrounds

- **Format ▸ Bar and milestone colour…** gives each swimlane one of ten colours: Blue, Orange, Green, Purple, Gold, Teal, Rose, Olive, Steel or Brown.
- **Format ▸ Swimlane background colour…** gives each swimlane a light tint of its bar colour, White or Grey.

A choice is drawn at once. If you choose with the keyboard, press Enter. It goes with the swimlane's name, on both pages and in every export. **Default bar and milestone colours** and **Default background colours**, in the two boxes, take the choices back.

Gold is the lightest of the ten on a white slide. Pick another one for a swimlane that must stand out.

![White and Grey backgrounds, a milestone added by hand, a logic link and two risks](manual/extras.png)

## 12. Tasks and milestones added by hand

On the Timeline you can add something that is in no file. In the picture above it is *Board review*.

1. Choose **Edit ▸ Add a task or milestone…**.
2. Type a **Name**, choose the **Kind** (Task or Milestone) and give the date or dates.
3. Choose a **Swimlane**, or type a name under **New swimlane**. A new swimlane is drawn last.
4. Press **Add**.

The item has a dashed outline and a line in the legend. **Format ▸ Hide the "added by hand" mark** takes that mark off the slide, the PowerPoint and the PDF. The DATA table and the Excel export always say which items were added by hand, and so does the record inside every exported file (chapter 18).

An item cannot be edited: remove it with the × beside it in the same box, and add it again. **Edit ▸ Remove the items added by hand** removes them all. Up to 50 items are possible. They go when you clear the page or load another file over the old one.

## 13. Logic links

A link is an arrow from one item to another. Marco draws only the links that you add. It does not draw the schedule's own.

![The Logic links box](manual/links-box.png)

- **Drag:** drag one item onto another on the slide. The first comes before the second.
- **Click:** click the first item, then the second. Open **Edit ▸ Logic links…**: both are filled in. Choose the type and press **Add logic link**.
- **Choose:** pick both items in the lists **From (predecessor)** and **To (successor)**.

The types are FS (Finish-to-Start), SS (Start-to-Start), FF (Finish-to-Finish) and SF (Start-to-Finish). A drag uses the type chosen in the box.

Each link has an × in that box. **Edit ▸ Remove all links** removes them all. You can add up to 200. A link never moves an item. A link between two items on different slides is not drawn, and the page says so.

## 14. Risks

**Data ▸ Risks…** takes a risk register, an Excel sheet. **Download the risk template** gives you the layout:

| Column | Holds |
|---|---|
| A | The swimlane |
| B | The risk |
| C | The possible impact in days: `30`, `30 d`, `6 wk` or `2 mo` |
| D | The probability: High, Medium or Low |
| E | The date it may happen |

Each risk is a triangle in its swimlane: red for High, amber for Medium, green for Low. Its label says RISK, its name, its date and its impact. A risk in a swimlane that your list does not have gets a band of its own, and the page says so.

One register serves both pages. It stays when you clear the page. **Clear risks**, in the same box, removes it.

## 15. Driving slack

Driving slack is how far a task can slip before it pushes a chosen task to the right. It needs a schedule in both slots of Compare.

1. Choose **Data ▸ Driving slack…**.
2. Type the **Target task's Unique ID** and press **Set target**, or pick a task from the list and press **Use this task**.
3. Press **Show driving slack** to write it on the slide, after each task's name: *DS 40.00 d* means 40 working days. **Show the change from PRIOR** adds the change.

With a target set, the DATA table and the Excel export have the values of both schedules, on the slide or not. A dash means that the task does not lead to the target. **Clear the target** ends it.

## 16. What pushed a task: Pushed by / Why

For each task of a schedule that slipped, Compare works out which of its predecessors pushed it. You find it in two columns at the end of the change log: **Pushed by (Unique ID)** and **Why**.

- **Pushed by** gives the Unique IDs of the direct predecessors that drive the task now and that moved later themselves.
- **Why** gives a reason when no predecessor did: the task's own duration or progress, a constraint, a leveling delay, no predecessor, and so on. Marco never guesses.

To write it on the slide too, choose **Format ▸ Show "Pushed by / Why"**. Each slipped line in the CHANGE SUMMARY then ends with *pushed by UID 31*, or with the reason. Only Unique IDs are written, never the name of the predecessor. **Format ▸ Hide "Pushed by / Why"** takes it off.

![Driving slack after the names, and "pushed by" in the CHANGE SUMMARY](manual/pushed.png)

Read it as a chain. Here the roof (40) was pushed by the foundations (31), the walls (41) by the roof, and the milestone by the walls. The change log says of task 31 that its own duration or progress moved it.

This rule has not been compared with MS Project's Task Path. Check a few tasks there before you rely on it.

## 17. The CUI marking

Marco starts with the marking **CUI**. A strip at the top and at the bottom says *Controlled Unclassified Information*. The same words are on every PowerPoint slide, every PDF page, every printed page, and in the header and footer of the Excel sheets.

If your list is not CUI, press **Mark Unclassified** at the top right. The strips turn green, and the pages and all exports follow. The button then reads **Mark CUI** and takes you back.

![Where the marking is set: the button beside Quit](manual/marking.png)

The marking is a label. Marco does not know what your list holds: you decide, before you export. **Help ▸ Handling & export control** opens the handling notice.

## 18. Export and print

| Choose | You get |
|---|---|
| **File ▸ Export PowerPoint** | The slides as shapes you can move, recolour and edit |
| **File ▸ Export PDF** | The slides as pages |
| **File ▸ Export Excel** | The tables behind the slide, the change log among them |
| **File ▸ Print every slide** | Each slide on a sheet of its own, with the marking |

The PowerPoint and the PDF are named after the slide's title. All of them look like the Bright view, whichever view you use.

**Printing** marks every page in Microsoft Edge and Google Chrome. Another browser prints one page that says it cannot. Do not use "Selection only" in the print box. To send a slide to somebody, use **Export PDF** instead of printing to a PDF: only an export can be restored.

**What travels in a file.** Every export also carries what the slide was made from, so that it can be restored: the items, their Unique IDs, the dates, the percents, the links and the risks. It holds only the tasks that you selected, not the rest of the schedule. You do not see it on the slide, but anyone can open it: in the Excel file it is on open sheets whose names end in "(restore)", in the PowerPoint in the alt text of the shapes and in a hidden part of the file, in the PDF in an attached file. That goes too for what you have hidden and for tasks outside the date window: the page tells you when you hide the % complete, and as long as a window leaves tasks off. Think of this before you send a file outside.

## 19. Restore a slide

Marco keeps nothing when it stops. To go on later, keep an export.

1. Choose **File ▸ Restore a slide…**.
2. Drop a PowerPoint, PDF or Excel file that Marco exported, or press **Choose a file**.

The slide comes back on the page it came from, with its title, dates, links, risks, colours and rows. Before you restore, export what is on the page: the restored slide takes its place.

- **Check the marking.** A slide saved as CUI marks both pages CUI. A slide saved as Unclassified does not change a page that is marked CUI: press **Mark Unclassified** yourself if that is right.
- **Check the data date.** Only a date that you had set comes back. Without one, the red line stands at the schedule's status date or, for a list or a schedule without one, at today's date.
- A PowerPoint that you opened and saved in PowerPoint restores too. What you changed there by hand does not come back: Marco draws the slide from its own record.
- To choose other fields, or to see "Pushed by / Why" again, load the schedule files again. An export does not carry the whole schedule.
- A PDF made in the browser's print box cannot be restored.
- A file to restore can be up to 20 MB.
- An older version, LODESTAR, refuses a slide that uses something it does not know. Use the same version, or a newer one.

## 20. Undo, Clear and a new file

- **Edit ▸ Undo** and **Edit ▸ Redo**, or the two arrows at the top, step through your last 60 changes, loads included. **View ▸ Change history** lists them above the slide, **View ▸ Session log…** in a box.
- **File ▸ Clear** empties the page. Undo brings it back.
- **Quit** ends Marco, and everything on the page is gone.

What stays, and what goes:

| | A new file over the old one | Clear |
|---|---|---|
| The title | Goes: the new file's name | Goes |
| Items added by hand | Go | Go |
| The date window and the timeline rows | Stay | Go |
| Logic links | Stay, if both items are still there | Go |
| Swimlane and include fields | Stay, if the new file has them | Go |
| Colours and backgrounds | Stay | Stay |
| Hide % complete | Stays | Stays |
| Risks, the data date and the marking | Stay | Stay |

## 21. The four views and the keyboard

The list at the top right, or the **View** menu, changes how the page looks: **Bright**, **Dark**, **High contrast** or **Console**. Your browser remembers the choice. The exports and Print always look like Bright.

| Keys | What they do |
|---|---|
| Ctrl+K | Find one of the most used commands (chapter 2) |
| Ctrl+Z | Undo |
| Ctrl+Y or Ctrl+Shift+Z | Redo |
| Left and right arrow | The previous or next slide |
| Enter or Space, then up and down | Open a menu and move in it |
| Esc | Close a menu, a box, the tour or the full screen |

On a Mac use ⌘ in place of Ctrl. The page itself writes ⌘ on every computer. **Help ▸ Keyboard shortcuts…** shows this list, and **Help ▸ Show me: Drag to link** and its neighbours play short demonstrations that change nothing.

## 22. Your data stays on this computer

- Marco never connects to the internet, and it has no AI. Its address, `127.0.0.1`, is one that only this computer can reach.
- What you load is held in memory and is gone when Marco stops. Only your exports stay, where your browser saves them.
- To read a `.mpp`, Marco writes a copy into a private temporary folder and removes it when the file is read. If Marco was stopped by force in that moment, a later start removes what was left behind.
- While Marco runs, another program on this computer, or another person signed in to it, could open the page too. On a shared computer, press **Quit** when you are done.
- Your browser may have features of its own that send text to the internet: translation, writing help, an assistant beside the page. Marco asks the browser not to use them. For sensitive work, switch them off or use a private window.

## 23. Limits worth knowing

- **Dates come from the file.** Marco does not schedule. If the file is wrong, the slide is wrong.
- **Compare counts calendar days**, and it compares dates. A task whose stops changed while its dates did not reads as unchanged.
- **A bar ends at the start of its finish day.** You notice it only in a window of a few weeks.
- **Work stops** come from the file's work records. For a task you rely on, check MS Project.
- **On a crowded slide the type is small**, above all in the CHANGE SUMMARY. Use a date window, or fewer tasks. **Hide % complete** also gives some room back.
- **The order of the swimlanes** cannot be changed in Marco. For a list, change the order of the rows.
- **Not offered:** thirds of a month, hours, week numbers, and a fiscal year that starts in another month than October.
- **A very long list is slow.** Fifteen hundred tasks can take ten seconds or more for each change.
- **Use a current Microsoft Edge or Google Chrome.** Firefox and Safari have not been tried.

## 24. Troubleshooting

| What you see | What to do |
|---|---|
| *Marco is not answering — is its window still open?* | The small text window was closed. Start Marco again, then load or restore your slide. |
| *Nothing is drawn yet: choose the field …* | Choose the **Swimlane field** and the **Include flag** at the right (chapter 4). |
| The Flag or Text field I need is not in the list | The file does not use it. Fill it in MS Project, save, and load the file again. |
| *No Java runtime was found …* | Install Java 17 or newer, or save the schedule as XML in MS Project and load that. |
| *The .mpp converter was not found …* | Put the `mpxj` folder back beside `Marco.pyz`. |
| *No usable rows in …* | Compare your sheet with the template: headings in row 1, no date word in the heading of column C, dates in D and E. The rows that were left out are listed on the page with the reason. |
| *… was not loaded: a list slot takes an Excel list (.xlsx) …* | Save the list as `.xlsx`. Older `.xls` files and text files are not read. |
| Tasks are missing from the slide | Look for *DATE WINDOW* or a list of left-out tasks under the slide, and at the include flag in MS Project. |
| No check for a task at 100% in Excel | Write a word such as `Complete`. Excel stores 100% as a number. |
| Renamed tasks read as REMOVED and NEW | Give both Excel lists the Unique ID column, with an ID of its own in every row. |
| The red line is in the wrong place | If **File's status date** or **Computer's date** stands beside the slider, press it. If not, set the date you want (chapter 7). |
| *Nothing restored from …* or *That file carries no slide record …* | Only a PowerPoint, PDF or Excel file that Marco exported can be restored. Load the original list. |
| The other page still shows CUI, or no longer does | There is one marking for both pages and all exports. Set it with the button beside **Quit**. |

Questions or issues: David Politte, [david.j.politte@nasa.gov](mailto:david.j.politte@nasa.gov). Name the version, at the bottom right of the page.

## 25. What is new in 3.1

**A summary task has a dark part**, as a task has: to the status date when all work up to that date is done, or to the first day of work left undone under it (chapter 9). The words beside the dark key under the slide are now *Shaded: work done*. A file you exported before 3.1 keeps its plain summaries when you restore it. Load the schedule again to see them dark.

**Marco is stricter about the programs it starts.** It takes them only from folders your computer names in full, never from the folder you started it in. You do not have to do anything.

What was new in 3.0:

The program is called **Marco**. It was LODESTAR. The slides, the menus and your exports are the same, and everything LODESTAR 2.1 or later exported can be restored. An Excel export still has a sheet named **LODESTAR**: a restore looks for it, so do not rename it.

The first page has the robot on it, the button **Show me the way** (it was *Take a star fix*), and no longer the small animation of a list that becomes a slide.

What was new in 2.10:

- **You choose the rows of the timeline**, up to three, with fiscal years from October to September: **Format ▸ Timescale…** (chapter 8).
- **A bar in progress shows its % complete**, for tasks and for summaries (chapter 9).
- **The finished part looks the same in every swimlane**: almost black in the Bright view and in the exports, almost white in the three dark views.
- **You can hide both** with **Format ▸ Hide % complete**.
- Exports of older versions can be restored. LODESTAR 2.9 and earlier refuse a slide with its own timeline rows or with the % complete hidden.
- **The last LODESTAR** corrected what the program says: that an exported file still holds the tasks outside the date window (chapter 7), and what a restore brings back (chapter 19). On Windows, the starter says what to do when Python is missing. No slide changes.
