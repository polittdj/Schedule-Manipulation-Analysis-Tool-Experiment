# The operator's request for the NEXT LODESTAR build — received 2026-12-18 ~16:40Z (lead A186). NOT started. For the hand-off.
Source: the operator's Word document "Next LodeStar Build Request" (uploaded to the lead's session; NOT committed — the CUI
guard blocks .docx, and its one screenshot shows a schedule of theirs: neither the file nor the picture goes in the repo).
THE OPERATOR's INSTRUCTION (verbatim): "I am loading a document that at this time is simply for you to read and make note of so
that when you create the handoff for the next session these things are taken into account. Don't start fixing them now. Ask me
any clarifying questions if there is anything that doesn't make sense or you have issue with. Make sure the next session begins
with Plan Mode and approach's the session in the most efficient way possible and still gives us solid dependable results."

## THE DOCUMENT's TEXT (verbatim; its typos kept)
Changes that I want made to the program in the next build

In the change log the information is redundant, especially when there is only one task in the swimlane. When there is only one
task in a swimlane there is no reason to note "worst slip" and the task name and the delta for the start and finish twice. Just
list it once. Also, when there is more than one task in a swimlane you can list worst skip and the task name and the delta for
the start and finish but don't list the same task again. Only list tasks that are in the smimlane once. I also want for all
tasks the Start date delta to be listed before the finish date delta. If there is only one task in a swimlane then don't put
Worst Slip in front of the task title and delta etc.

For any tasks or milestone that slips I would like to know the UID of the driving predecessor that caused the slip for each
task or milestone. I realize that this can only be generated if the files are provided to you in .mpp format. The program will
have to do logic traces and determine which predecessors were the correct one or ones that pushed the task to the right. Don't
assume.

I also want at the top and the bottom of the PowerPoint export where you write "Controlled Unclassified Information CUI" to be
font size 9 by default.

I also want the default user view for the Lodestar to be Bright and not Dark. When the user is uploading .mpp files I want the
status date to automatically be set at the same status date found in the most recent .mpp file as the default.

Obviously fix the program so that you can type a Data Date in manually and it shows correctly. If I change the date range to
prior to when the date was originally showing I want the color of the swimlanes to continue across the page and remain uniform.
I will include a screenshot for reference of what it is doing now. I do want the user to be able to manually add a task(s) or
milestone(s) to the chart and manually select which swimlane it will go as well as have the ability to create an entirely new
swimlane if they want too and have the OnePager automatically reformat everything so that all of the dates are correct and
everything is sized correctly. I also want to be able to on the Timeline page to have the OnePager created from multiple tasks
on multiple schedules. Each schedule would use the same Swimlane field and Flag field however there could be duplicate Unique
IDs because they are independent .mpp schedules. Just note in the export which .mpp file the tasks are associated with and then
continue as you have been doing. The Add a field is pretty much useless the way it is. Lets change the way it works. I want to
be able to add fields to the export file in Excel but not have them show in PowerPoint or .pdf exports. [a screenshot here]

I want to be able to change the color of the swimlanes if I wish. I don't want to have all of the options shown all at one
time. Mirror the way Microsoft uses drop down menus and title bars and reformat the tool as such. I do want it to be intuitive
to use but there is just too much going on showing at one time. If it is not a required field then put it in a drop down menu
in a title bar.

On all exports list the task UID and the name of the schedule it is associated with for every task along with all of the other
data requested.

## THE SCREENSHOT, described by the lead (not committed)
A Compare slide ("<prior>.mpp -> <current>.mpp"), the date range widened to start EARLIER than the data: the part of the plot
left of a vertical line (the months added on the left, where the data date's dashed red line stands) is drawn on a LIGHTER
ground than the part to its right, in every swimlane band — the bands' colour is not uniform across the page.

## THE LEAD's READING — 13 items (each is a requirement to PLAN, not a design)
 1. Change log: one line per task per swimlane; no "worst slip" prefix when the swimlane holds one task; with several tasks the
    worst-slip task is named once and not listed again; START delta before FINISH delta everywhere.
 2. NUMBERS / LAW 2: for every slipped task or milestone, the UID(s) of the DRIVING predecessor(s) that pushed it, from a logic
    trace of the .mpp files ("Don't assume"): only when .mpp files are given. Needs the engine's driving-slack trace and an
    independent oracle (SSI's driving-path exports exist in the intake) — a parity-class stage with Fable verifiers.
 3. LAW 1 surface: the PowerPoint export's top and bottom marking lines at 9 pt by default.
 4. Default view = the bright one, not dark.
 5. Default data date on .mpp upload = the status date of the MOST RECENT .mpp (2.5.0 uses the CURRENT slot's on Compare and
    the file's on the Timeline: the multi-file Timeline of item 9 needs this rule).
 6. A TYPED data date must commit the date typed (DELIVERY-PROBE's defect 1, also in 2.4.0: each keystroke submits).
 7. Widening the date range to before the data keeps the swimlane bands' colour uniform across the page (the screenshot).
 8. Manually add task(s) / milestone(s) to the chart, choose the swimlane, create a new swimlane; the layout re-flows.
 9. Timeline from SEVERAL schedules (.mpp), one shared swimlane field and flag field; UIDs can repeat across files, so a task's
    identity becomes (file, UID); every export names the file of each task. (model/: `unique_id` is the SOLE identity today —
    this is a model-level change for LODESTAR's document, to be planned first.)
10. "Add a field" re-thought: added fields go to the EXCEL export only, never onto the PowerPoint or PDF. (This also settles
    2.5.0's open question 3, the day's length on a duration extra's bar label: the labels lose their extras.)
11. Swimlane colours can be changed by the user.
12. The page re-organised like a Microsoft application: a title bar with drop-down menus; only REQUIRED fields stay on the
    page, everything optional moves into the menus. (DESIGN-SYSTEM.md applies; a UI stage of its own.)
13. Every export lists each task's UID and its schedule's name with the other data.

## ASKED OF THE OPERATOR (2026-12-18; their answers go below, verbatim)
See the lead's message; defaults stated there.

### THE OPERATOR's ANSWERS (2026-12-18 ~17:20Z, verbatim)
"those swimlane names are test data and it doesn't matter. 1. Yes 2. Yes 3. Give the option to show manually added or not
on the OnePager export. 4. Yes 5. Yes 6. Yes 7. Yes"
The questions they answer (the lead's message of ~16:45Z):
 1. Driving predecessor: the IMMEDIATE predecessor(s) that pushed each slipped task, not the chain to the root cause -> YES.
 2. "Most recent .mpp" = the file with the LATEST STATUS DATE, not the last uploaded -> YES.
 3. Manually added tasks marked as such on every export -> NOT a plain yes: "Give the option to show manually added or not
    on the OnePager export." So: a user option (show the "manually added" mark, or not) on the One-Pager export. The lead's
    reading, to be confirmed in the plan: the RECORD inside the export always knows which items were added by hand (a restore
    must not turn them into schedule data); the option governs only what the slide / page SHOWS.
 4. The 9-pt marking lines apply to the PDF export too -> YES.
 5. UID + schedule name go in the tables and the Excel export, not on every bar label -> YES.
 6. Several schedules on the TIMELINE only; Compare stays one prior against one current -> YES.
 7. Three smaller builds (quick fixes 1, 3, 4, 5, 6, 7, 13; numbers and data 2, 9, 10; the interface 8, 11, 12), each
    delivered for a test -> YES.
The screenshot's swimlane names are TEST data (their word): the picture may be kept with the notes if a later lead needs it.
ALSO (verbatim): "I will defer to your expertise and let you decide how to plan and execute my requests moving forward as well
as when to progress to the next session. Just be VERY CLEAR regarding what you want me to do and when such as when you want
this session to end and when you want me to begin a new session and what model to put that new session on and what effort."
THEIR TEST OF 2.5.0 (verbatim, same message): "I ran the PowerShell commands you gave me and everything loaded fine if that
is what you were asking. The program did have the known issues you already stated." — the lead asked back for an explicit
pass / fail before the merge (the merge gate is THEIR word that the test passes).

## THE LEAD's ADDITIONS for the next plan (found at 2.5.0's close-out; the operator has not asked for these)
- REVIEW-B N2 (2026-12-18): an IN-PROGRESS task with no Stop date in the file is drawn UNSHADED and the page says nothing
  (tracked references/TP1_Library_Progressed.xml, UIDs 14 / 21 / 22 at 60 / 40 / 30 %, under the legend "Shaded: work done
  through the Stop date"; the Excel sheet shows the percent with an empty Done part). No tracked file AS TRACKED shows it.
  A notice (or a ruled fallback) belongs in build 2 (numbers and data).
- REVIEW-B N1: a list's year before 1000 (0226 …) is labelled with two digits; with DELIVERY-PROBE's finding 2 it is one
  defect: "a year before 1000 in a list" — build 1 (quick fixes) could refuse or flag such a year by name.
- The follow-up list ruled out of 2.5.0: ADR-0575 §7 (OLD-1 … OLD-9, R-7 … R-10, the same-computer exposure, dead code,
  the stopped page naming launchers the zip does not hold).
- CI: the two test jobs take about 3 hours each; splitting them into parallel shards is the FIRST process change (its own
  PR from main, ADR-0564's rule).
