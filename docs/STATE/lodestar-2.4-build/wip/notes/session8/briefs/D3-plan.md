# Brief — ONE PLAN for what the slide draws (stage D2, as the operator's rulings 22 and 24 change it) AND for MORE THAN ONE SLIDE (rulings 23, 25, 26, 27, 28)

Read $B/COMMON-S8.md first (B=/tmp/claude-0/s/422178489013/scratchpad/build). Your id: `D3-plan`. Notes: $B/notes/D3-plan.md.
Scratch: $B/scratch/D3-plan/. You write a PLAN and BRIEFS under $B/plan10/; you build nothing and edit no file of the repository.

INPUT (all TESTIMONY until you re-run what your plan rests on).
- docs/STATE/lodestar-2.4-build/CONTRACT.md: the operator's ask, rulings 1-28 WHOLE (19-28 are of 2026-12-05, in three sections,
  verbatim), "### D6", D7, G34, G35, G38, G43, G49, G50, R-L1; STAGE-RULES.md; the ADR on rows left off (docs/adr/, ADR-0545).
- Stage D2's plan as attacked and revised: $B/plan9/D2-PLAN.md, REVISION-D2.md, briefs/ (six + _COMMON-D2.txt), $B/maps9/.
- The two new maps: $B/maps10/D3-map-msp.md (where MS Project ends a bar's finished part; counts over the two real files) and
  $B/maps10/D3-map-pages.md (everything that assumes one slide; capacity; the byte pins; the split's options).
- The lead's lessons at every carry-in: docs/STATE/lodestar-2.4-build/wip/notes/session8/S8-lead.md (every "LESSON", and group
  5's entry: a builder that ended on a background run returned nothing — say in every brief "never end your turn on a run").
- The tree: the main tree at `2ba98ec3` (all of stage C but ruling 16), READ-ONLY; scratch copies by `git archive`. D2's
  prototype of the layout ($B/scratch/D2-plan/proto) is of an older head: re-make what you need on a copy of `2ba98ec3`.
LOAD: you are alone on a 4-core machine: ONE python process at a time, no whole test directory, nothing left in the background.
Never end your turn on a run: finish it or say it did not finish.

WHAT THE OPERATOR RULED (it binds; quote the rulings, do not re-word them in the plan's authority section).
- 22: the finished part of a bar is a lighter shade of the bar's colour plus a thin line where "done" ends (plan9's O1 = A, its
  default: the done mark stays).
- 24: "I want you to match how Microsoft project does it." The finished part ends where MS Project's own bar ends. The map: in
  the operator's own files the Gantt "Progress" bar style runs from Actual Start to Complete Through and is shown for Normal
  tasks, not for summaries; every in-progress task carries `Stop`; `Stop` equals Actual Start + Actual Duration walked in the
  task's calendar except mostly where the actual work is SPLIT; percent x calendar length (plan9's b.2) is more than a day off
  on nearly every task. So plan9's `progress_x` formula FALLS. YOUR DEFAULT: the finished part ends at the task's `Stop` date
  (the file's own "end of the actual portion"); 100 % -> the whole bar; 0 %, or no `Stop` in the file -> NO finished part (never
  a guess, and the page says so once if any selected in-progress task has none); a summary -> none (as MS Project's own views);
  an Excel list holds no percent -> none. The operator will compare ONE bar by eye in MS Project (Unique ID 6997 of the first
  real file: the map gives the three candidate dates); their eye may move the rule from `Stop` to the calendar walk. So write
  the rule as ONE function with ONE named switch between the two, both tested, the default `Stop`; say exactly what moving the
  switch costs. EVERY sentence of this item is "NUMBERS — the lead's model checks this". Decide how the date reaches the layout
  (Timeline: the document's item; Compare: CURRENT's), whether it is kept in the record (a restore holds no schedule: a 12th
  cell? what do the released 2.2.x / 2.4.0 readers do with it — run them) and whether it is page-only or travels (Law 1).
- 23, 25, 26, 27: NO TASK IS EVER LEFT OFF. A label NEVER loses a field. When a slide is too full the output goes to ANOTHER
  SLIDE — as many slides as the tasks need — for EVERY document (schedules and Excel lists, Timeline and Compare). A list that
  FITS one slide stays byte-equal to 2.4.0's six exports and to 2.2's record (prove it on a prototype: the pins are the
  tripwire). "Left off the slide, named below" (ADR-0545) ENDS: plan what becomes of `left_off`, its cap, `size_notes`, the
  left-off lists on the page and in the exports' notes / annex / Notes sheet (G50), and of every test the map lists as moving.
- 28 (answered after the maps were made): THE TEXT STOPS SHRINKING AT A READABLE SIZE — a label of 5.0 pt (the map: about 59
  rows a slide with one swimlane, 54 with six) — and what does not fit at that size goes to ANOTHER SLIDE. So the size ladder
  ends at the step you name as "5.0 pt" (define it exactly, by the ladder's own constants: NUMBERS — the lead's model checks
  this); the smaller steps are no longer reached by ANY document. THE CONSEQUENCE, already told to the operator: a DENSE Excel
  list that 2.4.0 squeezes onto one slide below that size now comes out on more than one slide — "byte-equal to 2.4.0" holds
  for a list that fits AT THE READABLE SIZE. Find out, by running it, whether the byte pins' own list
  (`tests/reports/test_record_2_2.py`) and the page-space population's cases fit at that size; count how many pinned or
  golden outputs MOVE because of ruling 28 alone, name each, and say which are released-behaviour pins (2.2 / 2.4.0) — the lead
  must see that list before anything is built. The "Dense" / "Extremely dense" sentences: say which cases remain.

SCOPE. IN: everything of plan9 that the rulings leave standing (carry it — do not re-plan it; mark each plan9 brief KEPT,
CHANGED (how) or FALLEN) and the pages. OUT, and say so: ruling 16; stage E; stage F (version, README, installers); any new
control beyond what several slides need on the page; POLARIS² pull requests (POLARIS is FROZEN for merges — but the reports
and `web/onepager.py` are SHARED code: say exactly what POLARIS²'s One-Pager page would then do with a list that does not fit,
and what you propose: it follows the shared code, or it keeps one slide behind a switch whose default keeps its bytes).

DO, IN THIS ORDER.
1. Re-run the maps' load-bearing facts yourself, one line each (the counts over the two real files; the capacity numbers; that
   the released readers open a two-slide deck; that `schedule_read` keeps `std:Stop` on every task).
2. THE ORDER OF THE WORK — your first design decision, argued with file ownership: the pages map says pages come AFTER D2's
   layout, exporters, painters and oracle. Attack that: would paging the LAYOUT first (one sub-stage that makes `Layout` a list
   of slides and teaches each painter and exporter to loop) keep D2's painters from being written twice? Choose, and show the
   file-ownership table that proves no two sub-stages of one group share a file.
3. THE DESIGN OF SEVERAL SLIDES: what is split (by swimlane while a swimlane fits a slide; a swimlane too tall for one slide
   continues on the next, its header saying so) and in what order (the sheet's / the schedule's own order — never re-sorted);
   what EVERY slide carries (title, subtitle, the same time scale and window, the today line, the legend — only the entries
   that slide uses, or all? — "Slide k of n"); the notes; LINKS whose two ends land on different slides (never silently
   dropped: what each slide draws and says); G49's "drawn" and the driving-slack legend with pages; Compare (a matched pair
   never split across slides); what the PAGE shows (n slides stacked? one at a time with plain-form "previous / next" that
   works with scripting off? print prints all; full-screen; the tour stays 7); PowerPoint (n slides, one record for the deck);
   PDF (n pages; today's annex page); Excel (does anything change?); the record and a restore from a deck of several slides;
   `/api/state` (no new key unless the script painter cannot page without it — then which, and why R-L1 allows it); the words:
   every sentence that says "left off" today, and the new ones ("Slide 2 of 3"; "This schedule needs 3 slides: …").
4. THE ORACLE AND THE TESTS, each able to FAIL: every slide passes the page-space oracle on its own; NO TASK MISSING AND NONE
   TWICE — the union of the slides' items is exactly the selected set (name the mutant that drops the last row of slide 1);
   a list that fits is one slide and byte-equal; a matched pair is whole on one slide; a link across slides is said; the five
   painters agree per slide; contrast and the done mark as plan9 has them.
5. THE PLAN FILE `$B/plan10/PLAN-10.md`: (a) the rulings against the tree and against plan9, sentence by sentence; (b) the
   design; (c) the sub-stages — id, one line, files OWNED, dependencies, GROUPS; each a few hours of ONE builder on a model
   weaker than the lead's (cut anything larger); (d) the oracle; (e) QC-3 — every load-bearing assumption attacked with an
   executed check and its printed line, on a prototype where the claim is about bytes or capacity; (f) the byte pins; (g)
   UNVERIFIED; (h) questions for the LEAD (each with your default) and for the OPERATOR (plain words for a scheduler who is
   not a programmer; options A / B with what the slides would LOOK like; no more than four; only what is truly theirs).
6. One brief per sub-stage in `$B/plan10/briefs/` that STANDS ALONE (plan9's briefs are the model; copy a plan9 brief there and
   change it where it is kept; write "_COMMON-10.txt" for what every brief shares). Mark "LAW 1 — the lead's model checks
   this" and "NUMBERS — the lead's model checks this" on every item that deserves it.
7. End the plan with "HOW TO RUN IT" (the groups in order; the worktree commands; what the lead carries in and re-runs; the
   regression set once per group; what cannot merge before the lead's own model has re-checked it) and "HOW LONG" — the number
   of sub-stages and groups, and an honest range of agent-hours, said as a range and as an estimate.

RETURN (under 400 words): the path of the plan; the order you chose and why; the sub-stages (id — one line — group); what of
plan9 is KEPT / CHANGED / FALLEN; the design choices you made where the rulings were silent; the three assumptions you trust
least; the questions for the lead and for the operator; the range of agent-hours.
