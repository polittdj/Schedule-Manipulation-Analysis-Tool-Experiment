# Brief — MAP the ground for two rulings of the operator (2026-12-05): a bar's finished part ends where MS PROJECT's own bar ends (ruling 24); NO task is dropped — extra fields give way first, then a SECOND PAGE (ruling 23)

Read $B/COMMON-S8.md first (B=/tmp/claude-0/s/422178489013/scratchpad/build). Your id and your PART are in your prompt. You write ONE
map file, $B/maps10/<your id>.md, and edit nothing of the repository. Scratch: $B/scratch/<your id>/ (copies by `git archive`).

THE AUTHORITY: docs/STATE/lodestar-2.4-build/CONTRACT.md — "The operator's answers of 2026-12-05" (rulings 19-24, verbatim there),
"### D6", G34, G35, G43, G49, R-L1, and STAGE-RULES.md. THE PLAN THESE RULINGS CHANGE: stage D2's, kept in the repository under
docs/STATE/lodestar-2.4-build/wip/notes/session8/plan9/ (`D2-PLAN.md`, `REVISION-D2.md`, six briefs, `maps/`). Read REVISION-D2.md
and the plan's sections on `progress_x`, the extras' run and "what gives way" before you start: your map says what of them FALLS.
THE TREE: the main tree at `e9b7dca7` (stage C built but for ruling 16), READ-ONLY. Run code only on a scratch copy
(`git -C <main> archive e9b7dca7 src tests tools pyproject.toml lodestar | tar -x -C <scratch>`; prove the import once).
A map is FACTS WITH EVIDENCE: for each fact the file and the NAME (function, constant, test), and for each behaviour the command
you ran and the line it printed. Never a line number alone. Say UNVERIFIED where you did not run it. You are one of two mappers
on a 4-core machine: ONE python process at a time; no whole test directory.

PART `msp` — WHERE MS PROJECT ENDS THE FINISHED PART OF A BAR, and how LODESTAR can say the same from the file.
(1) THE RULE, from Microsoft's own documentation (use the Microsoft Learn tools and Microsoft's support pages; quote the sentence
and give the page's title and address; never invent a field name): what the Gantt chart's progress bar is drawn FROM and TO (the
Bar Styles dialog's "Progress" row); the definitions of the fields involved (`% Complete`, `Actual Start`, `Actual Duration`,
`Actual Finish`, `Stop`, `Resume`, "Complete Through" if it is a field, `Physical % Complete`); how `% Complete` is computed
(actual duration over duration) and in which calendar; what happens on a split task, a milestone, a summary task, a manually
scheduled task, an elapsed-duration task, 0 % and 100 %. Say plainly which sentences you could NOT find in Microsoft's own pages.
(2) THE CONVERTER: MPXJ (vendored under tools/mpxj/: read what is there — jar names, version, any docs) — what its documentation
says about "Complete Through" and `Stop`; what `MpxjToMspdi` writes per task.
(3) THE FILES: convert the two committed real schedules (`00_REFERENCE_INTAKE/mpp/Large Test File.mpp` and `Large Test File2.mpp`
— NOT CUI, see CLAUDE.md; the conversion command is in CLAUDE.md, or use the tree's `mpp_bridge`) and COUNT, over every task with
0 < % Complete < 100: how many carry `Stop`, `Resume`, `ActualStart`, `ActualDuration`; for each of those, whether `Stop` equals
`ActualStart` + `ActualDuration` walked through the task's own calendar's working time (use the tree's calendar code — name the
function; do not write your own calendar), and by how much it differs when it does not (a table of the differences by size);
the same for summaries and for 100 % tasks (`ActualFinish`). Print aggregate counts only — no task names in your map.
(4) THE TREE: what `reports/schedule_read.py` reads and KEEPS per task today (`Stop` and `Resume` are listed as standard fields:
are their values kept on every task or only when the analyst selects them as extras?), what `OnePagerItem` carries (percent; any
date of progress?), what the record (format 4) carries, and the smallest change that would bring "the date the finished part
ends" to the layout for the Timeline and for Compare (CURRENT's). Law 1: is that date a page-only value or does it travel?
(5) PROPOSE THE RULE in exact words — the field or the computation, each edge case (no Stop in the file; Stop before the bar's
start or after its finish; a window that cuts the bar; a milestone; a summary; 0 %; 100 %; an Excel list, which holds no percent)
— and what it would print on five tasks of the real file against percent x calendar length (Unique IDs and dates only).
(6) What only the operator's own eye in MS Project can settle: name ONE check they can do in two minutes (which bar, what to read).

PART `pages` — MORE THAN ONE SLIDE, AND LABELS THAT GIVE WAY FIRST.
(1) TODAY, when a list does not fit: the layout's capacity logic in `reports/onepager.py` and `reports/onepager_compare.py` (the
floors, `left_off`, the cap of names, `size_notes`, what "left off the slide (named below)" does on the page, in each export and
in the record; ADR-0545 under docs/adr/). Measure: how many tasks fit ONE slide at the smallest sizes — one swimlane and six —
with plain labels, with dates at the bar, and (from D2's prototype if it still runs: $B/scratch/D2-plan/proto) with long extras.
(2) EVERYTHING THAT ASSUMES ONE SLIDE — name each with its file and function: the layout objects (`Layout`, `CompareLayout`), the
five painters (`lodestar_slide.js`, `onepager.js`, `onepager_compare.js`, `pptx.render_onepager_*`, `pdf.render_onepager_*`),
how a pptx gets its ONE slide and the record's part, how a pdf gets its ONE page, the Excel export, the page's preview
(`#lsSlide`, the tour, full-screen, print), the page-space oracle and its population, the links between items (a link whose two
ends would land on different slides), the legend, the today line, the window, the notes, G49's "drawn", the left-off lists and
their page-only names (LAW 1: what changes when nothing is left off), `/api/state`, the restore from a deck (which slide holds
the record? would the RELEASED 2.2.x / 2.4.0 archives still open a two-slide deck's first slide?), POLARIS²'s One-Pager pages
that share `web/onepager.py` and the reports (must they change, or can they keep one slide?).
(3) THE BYTE PINS: which tests pin an Excel list's six exports and its record, and whether a list that FITS one slide can stay
byte-equal when the code can make two; what an Excel list that does NOT fit exports today (so the operator can be told exactly
what would change for Excel lists if the rule applies to them too).
(4) LABELS GIVING WAY: how a label run is built and measured, where a longer label takes rows; what "a task loses its extra
fields" can mean mechanically (all tasks at once? only the tasks that do not fit? which first?) and what each choice does to the
count that fits (measure on the prototype or on today's labels); what the slide must then SAY so that a reader knows fields were
dropped (a silent drop is a false slide).
(5) DESIGN OPTIONS for the split, each with what it costs and what breaks: by swimlane (a swimlane never split while it fits a
page), by rows, the same time scale and legend on every page, "page 1 of 2" words, a swimlane that alone does not fit one page.
What happens past two pages. Give the three choices that are the OPERATOR's (plain words) and the ones that are the lead's.
(6) THE SIZE OF THE WORK: the files each option touches, grouped so that no two groups share a file; what can be built before
D2 and what must come after it (D2a owns the layout).

RETURN (under 350 words): the path of your map; the ten facts a planner most needs; what of stage D2's plan falls; every choice
that must be made and whose it is; what you did not reach.
