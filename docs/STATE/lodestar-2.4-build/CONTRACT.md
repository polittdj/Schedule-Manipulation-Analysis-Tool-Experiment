# LODESTAR 2.5 — the lead's build contract (WORKING FILE: folded into the ADR and deleted at close-out)

Unit: LODESTAR **2.5.0**, the native-`.mpp` unit — draft pull request #738, branch `claude/nice-fermi-vwsjau`
(amended 2026-12-04, ruling 10). Base: `main` @ `bb33bd23` (#744: LODESTAR 2.4.0, the dates at the bar — D1,
SHIPPED; merged into this branch as `e2a21b07`). Record **format 4**. The product version and the ADR number are
the NEXT FREE ones at close-out (fetch and list the open pull requests first); neither is reserved here. The 2.3
unit (`claude/lodestar-app-updates-q4xos3`: pagination, a 7-pt floor, 11 x 17) is SHELVED and nothing reserves
"format 3" for it: a reader takes formats 1, 2 and 4 and refuses every other number, 3 included, by today's
sentence (amended 2026-12-04, ruling 9). This folder keeps its name, `docs/STATE/lodestar-2.4-build/`, until
close-out; below, "2.4" and "2.4.0" mean the RELEASED dates program, never this unit (two quotations of
older text aside, each marked).

The three sections that follow are the operator's words, verbatim, and are the authority. Everything after them
is the lead's; it was amended on 2026-12-04 (session 5) from rulings 6-11 and from two read-only maps of the
tree (`<scratchpad>/maps/M1.md`, `M2.md`): each sentence rewritten is marked "(amended 2026-12-04, ruling N)"
or "(anchor moved, session 5)", and each NEW reading taken to apply a ruling is a flag from G38. Stage B's
plan is `<scratchpad>/plan/STAGE-B-PLAN.md`, its twelve briefs `<scratchpad>/plan/briefs/B0.md` … `B11.md`
(the lead checkpoints both into the branch, under `docs/STATE/lodestar-2.4-build/wip/notes/session5/` — `plan/`
and `briefs/`, first at `60ef7fab`; a scratch file may be later than its copy).
A stage reads this file FIRST; where it and the code disagree, the stage reports it.

## The operator's ask (2026-12-01, verbatim)

> 1. I want the start date for tasks to be to the left of the bar or at the very worst inside the bar closest
> to the left most side of the bar and in a contrasting font color to the bar so that it is easily visible.
> 2. I want you to add functionality to the program so that the user can still use the functionality that
> currently exists by dragging or selecting either excel files or powerpoint files previously created but I
> want to add the the ability for the user to be able to load native .mpp files and have the program give the
> user the ability to select the text field in the .mpp file that correlates to the swimlane name, as well as
> Flag field which would indicated whether that task should be included in the one-pager or not. The start
> date and finish date are standard fields in MS Project and you should have no difficulty finding those for
> tasks. For tasks that are pulled from .mpp files I want you to indicate progress made on tasks by shading
> them in a way to show that work has been completed based on the % complete filed in the .mpp file. I also
> want the user to be able to choose to add other fields such as Baseline Start or Baseline Finish by
> selecting from a dropdown menu that lists the standard fields in the .mpp file as well as the custom fields
> in the .mpp file. When doing a comparison between two .mpp files you will always match tasks by matching the
> Unique ID's. I also want to be able to load information in the Excel Template format for one project and a
> .mpp file for the other project. When this occurs I will leave it to you to decide how to best handle how
> the UI displays options that would be possible if both were .mpp files but are not possible if it a mix of
> an excel file and a .mpp file due to lack of information. In the case where you have two .mpp files loaded
> for comparison I want to be able to pick a target UID that exists in the schedule as well, even if it is not
> displayed on the One-Pager and for tasks that are displayed on the One-Pager that are logically linked to
> the target UID I want you to calculate the Driving Slack for that tasks and then give the user the ability
> to display that information as well as the delta between the previous month and the current months
> schedules.

## The operator's four rulings (2026-12-01, answered to the lead's questions, verbatim)

1. **Where the finish date goes once the start moves left:** "The task name can go either on the right or
   the left of bar but the start day for a task should always be to the left and the finish to the right of
   the bar, or inside the bar extents if necessary."
2. **Where Driving Slack and its delta are shown:** "Beside each item + tables" — text after the item's label
   on the slide with a show/hide switch, plus columns in the DATA drawer and the Excel export.
3. **Where the extra fields are shown:** "Show them in the program and have only the changes selected in the
   downloadable PowerPoint output and MS Excel and PDF deliverables." READ AS (flag G7): the fields the
   operator selects are shown on the slide and in the tables; the PowerPoint, Excel and PDF carry the
   SELECTED fields only — no unselected field of the schedule ever leaves the program.
4. **Sequencing against the 2.3 unit:** one pull request, the date placement behind one named switch.
5. **(2026-12-02) The bars with no room for a date on the left or inside** (about 8 % of the bars on the
   seeded population, 1,025 of 13,183 — the lead's question offered: keep 2.2's label, pad the time axis, or a
   line of its own): "for the roughly 8% of bars that have no room for the start date on the left or inside put
   the start and finish next to the title one whichever side works". READ AS (flag G2): such an item keeps ONE
   label, its name with both dates — `Name (start – finish)`, 2.2's text — set BESIDE the bar on whichever side
   it fits (right first, then left, 2.2's order), never inside the bar; only when neither side has room does it
   take 2.2's last resort, a line of its own just under the bar (the lead's reading: the ruling names no case
   for "neither side"; the count of such items is reported).

## The operator's rulings of 2026-12-03 on session 3's lead defaults (verbatim; they override the defaults in G23–G37 v2)

6. **The driving-slack comparator (G23):** "don't truncate the driving slack" — LODESTAR shows the engine's value to two
   decimals. (The product's Path page now shows two decimals too, "as SSI does": #743, ADR-0554, v1.0.306.)
7. **A Summary the file also marks Milestone (G28):** "yes" — it is a milestone.
8. **Slack leaving the program only while shown (G34):** "no - when you export I want all the data" — every export
   (PowerPoint, PDF, Excel, the record) carries the driving-slack values, the target and both switches whether or not
   "show driving slack" is on. Whether "all the data" reaches past slack — the names of flagged tasks left off the
   slide (G35 exports counts and Unique IDs only) and fields the operator did not select (G7: none leave) — was put
   back to the operator as a question; until answered, G7 and G35 stand.
9. **The 2.3 unit (G24), clarified and answered 2026-12-03:** "Shelve it" — `claude/lodestar-app-updates-q4xos3` is shelved;
   nothing here reserves "format 3" for it any more: readers take formats 1, 2 and 4 and refuse every other number,
   3 included, by today's sentence. If its features (pagination, a 7-pt floor, 11 x 17) return, they are rebuilt on top.
10. **How #738 is handled (lifts ruling 4's "one pull request"):** "Split dates out" — the dates at the bar (D1, with
   N1) ship as their OWN pull request, LODESTAR **2.4.0**; this branch continues as the native-.mpp unit, LODESTAR
   **2.5.0** (stage A's schedule core, then stages B-F).
11. **The scope of ruling 8:** "Slack data only" — exports always carry the slack values, the target and both switches;
   for everything else ruling 3 stands: only the selected fields leave (G7), and left-out tasks by count and Unique ID
   (G35).

## The operator's rulings of 2026-12-04 on session 5's open flags (verbatim; session 6)

The operator's words, typed 2026-12-04 ~10:40Z: "My rulings: G38, G39, G41, G49, G50 — take the defaults; G51 — (a),
leave task 0 out; G35's duration extras — keep 2 decimals."

12. **G38, G39, G41, G49, G50:** "take the defaults" — each flag's default, as its text below states it, is the ruled
    behaviour.
13. **G51:** "(a), leave task 0 out" — the project summary task (Unique ID 0) is left out by `select()` under a reason of
    its own, named on the page only; never drawn, so the Title it carries as its name never enters a document.
14. **G35's duration extras:** "keep 2 decimals" — the veto is not exercised: a duration extra shows stage A's
    `display()` at two decimals where the product shows one (the exception STAGE-RULES.md names stands).

## The operator's rulings of 2026-12-04 on the asks of 2026-12-04 (answers to the lead's questions, verbatim; session 6, ~17:30Z)

Asked by the lead as four questions with options; the option each answer chose is quoted verbatim.

15. **Options a file cannot support** — asked: "When the loaded files can't support an option (for example, an Excel list has
    no driving-slack data, but a .mpp does), what should LODESTAR's screen do with that option?" — answered: "Hide it + one
    plain line (Recommended)": the option disappears, and one short line says what loading a .mpp would add. This replaces
    stage C's planned DISABLED states (D5) for options a file type cannot execute.
16. **The delta basis** — asked: "Your new 'delta' (for example Baseline Finish versus the current Finish). Which version do
    you want in 2.5.0?" — answered: "MS Project's way (Recommended)": the analyst picks a date field of the same schedule
    (like Baseline Finish); LODESTAR shows Finish minus it in working days, exactly like MS Project's own 'Finish Variance',
    in the tables and every export. In 2.5.0.
17. **Driving slack** — asked whether the plan (how far each task can slip before it pushes the target task to the right,
    computed from the .mpp's links and calendar to 2 decimals, matching POLARIS's engine, the reason shown where it cannot be
    exact) is what the operator means — answered: "Yes, that's it (Recommended)". The edge cases (finished tasks, constraints,
    lags, different calendars, summary links) are to be checked by test and listed for the operator.
18. **Release plan** — asked when dragging bars up and down and adding tasks or milestones by hand should come — answered:
    "LODESTAR 2.6, right after (Recommended)": 2.5.0 ships without them; 2.6 is their own unit and design.

## The operator's answers of 2026-12-05 to the six questions asked with the test build (verbatim; session 8, 23:38Z)

The whole message, verbatim: "1.  A (however in MS Project a Flag field is a Yes/No choice) 2.  I need you to make me a desktop
icon for the new version in order to accomplish this.  Make the icon custom.  3.  I haven't tried using Edge yet.  Google Crome
is my default.  4.  A  5.  B (I don't want tasks dropped.  If you can't fit all the tasks onto one page then go to two but only
if you have too.  6.  I want you to match how Microsoft project does it."

19. **How the real schedules mark the One-Pager tasks** — asked: a Flag field (A), another Yes / No field (B), a Text field (C),
    not marked yet (D) — answered: "A (however in MS Project a Flag field is a Yes/No choice)". The include flag as built
    (Flag1-Flag20) is the right door. THE LEAD'S READING (a flag, cheap to reverse): the operator thinks of it as a Yes / No
    choice, so the page's words may say both ("the Yes / No (Flag) field"); nothing else is asked.
20. **A Desktop icon for the new version, custom** — said in answer to the port question: "I need you to make me a desktop icon
    for the new version in order to accomplish this. Make the icon custom." THE LEAD'S READING: the TEST BUILD gets its own
    Desktop shortcut with its own picture, beside the released LODESTAR's and never in its place (the test build is started
    with `--no-shortcut`, so it cannot re-point the released shortcut). Done the same day: `wip/notes/session8/test-build/`.
    Whether 2.5.0 itself should carry a new picture at release is NOT asked here and is not assumed.
21. **The browser** — "I haven't tried using Edge yet. Google Crome is my default." The laptop notes and every browser check
    of stage E are re-aimed: CHROME first (its translate offer, enhanced spell check, "Help me write", history / sync), Edge
    second. The translate question stays open, now about Chrome.
22. **How the finished part of a bar looks (D2's O1)** — answered: "A": a lighter shade of the bar's colour (darker for the
    dark colours in PowerPoint and PDF) plus a thin line where "done" ends.
23. **What gives way when labels are long (D2's O2) — and NO TASK IS DROPPED** — answered: "B (I don't want tasks dropped. If
    you can't fit all the tasks onto one page then go to two but only if you have too." So: a task loses its extra fields
    before anything else gives way; a task is NEVER left off; when all the tasks cannot fit one page the output goes to TWO
    pages, and only then. THIS IS NEW SCOPE — more than one slide — and it replaces "left off the slide, named below"
    (ADR-0545) wherever it applies. OPEN, asked back the same day: (a) the order (extras off first, then a second page — or a
    second page before any label is shortened); (b) what happens when two pages are still not enough; (c) whether an Excel
    list does the same or keeps 2.4.0's behaviour.
24. **Where the finished part of a bar ends (the lead's O3)** — answered: "I want you to match how Microsoft project does
    it." LAW 2: the finished part ends where MS Project's own Gantt progress bar ends for that task. To be ESTABLISHED before
    the layout is built (UNVERIFIED today): what MS Project draws to (its documentation), which fields of the file give that
    date (`Stop`? Actual Start + Actual Duration in the task's calendar?), and one bar compared by the operator's own eye in
    MS Project. Percent x calendar length is NOT the rule.

## The operator's answers of 2026-12-05 (the second message, ~23:55Z) on the second page, and the port (verbatim; session 8)

The whole message, verbatim: "http://127.0.0.1:47810/launch / http://127.0.0.1:47810/launch / The port is the same number. /
7.  B / 8.  A / 9.  A".

25. **A slide is too full — what happens first** — asked: labels lose their extra fields and only then a second slide (A), or
    a second slide first and every label stays whole (B) — answered: "B". **A LABEL NEVER LOSES A FIELD; the output goes to
    another slide.** THIS SUPERSEDES the "extra fields give way first" half of ruling 23 (the operator's "B" there chose that
    option's letter while their own words asked for no task dropped; asked again as question 7, they chose whole labels). The
    lead said so to the operator the same hour, to be corrected if wrong.
26. **Two slides are still not enough** — asked: keep adding slides until every task is drawn (A), or stop at two and name the
    tasks that did not fit (B) — answered: "A". **AS MANY SLIDES AS THE TASKS NEED; no task is ever left off.**
27. **Excel lists** — asked: the same rule (A: "This changes what 2.4 does today for big Excel lists"), or leave Excel lists as
    they are (B) — answered: "A". **AN EXCEL LIST THAT DOES NOT FIT ONE SLIDE ALSO GOES TO MORE SLIDES.** So "an Excel list's
    world does not move" now holds for a list that FITS one slide (its six exports byte-equal to 2.4.0's, its record to
    2.2's); a list that does not fit changes by this ruling — "left off the slide, named below" (ADR-0545) ends for every
    document.
- **THE PORT (the lead's question 2, an OBSERVATION by the operator on their Windows laptop, test build `ab48e3ec`):** started,
  quit, started again from the Desktop icon: `http://127.0.0.1:47810/launch` both times — "The port is the same number." So
  with `SO_EXCLUSIVEADDRUSE` and no `SO_REUSEADDR` (group 1, L-i) a quick restart re-opens the SAME port on Windows; the
  carried UNVERIFIED "a quick restart may open on another port" is settled for that machine. It also shows the two PowerShell
  lines of the test build's icon ran on Windows.

## The operator's answer of 2026-12-05 (the third message, ~00:00Z of 12-06) on the size of the text (verbatim; session 8)

28. **How small the text may get before a new slide starts** — asked: "A (what 'only if you have to' says) shrink to the
    smallest size first. One slide then holds about 115 rows, but the text is very small (about 3.4 pt). / B stop at a
    readable size (5 pt). One slide holds about 59 rows, and you get more slides sooner." — answered: "10.  B". **THE TEXT
    STOPS SHRINKING AT A READABLE SIZE (a label of 5.0 pt); what does not fit at that size goes to another slide.** A
    CONSEQUENCE THE LEAD TOLD THE OPERATOR THE SAME HOUR: with ruling 27, a DENSE Excel list that 2.4.0 squeezes onto one
    slide below that size will now come out on more than one slide — so "a list that fits one slide stays byte-equal to
    2.4.0" holds for a list that fits AT THE READABLE SIZE. The "Dense" / "Extremely dense" size sentences lose their cases
    accordingly. Which step of the size ladder is "5.0 pt" exactly is the plan's to define and the lead's to check (NUMBERS).

## Readings taken as FLAGS (each one place, cheap to reverse; the operator's to rule on)

- **G1** dates-at-the-bar applies to BOTH slides and to BARS only: a milestone keeps `Name (m/d/yy)` (F2 and
  F3 of ADR-0545 stand). On Compare it is the CURRENT shape's dates (a REMOVED row's only shape is its ghost).
- **G2** when a date has no place (no chart room outside the bar AND the bar cannot hold it; D1 widened the
  set — see G12) the item keeps ONE label, `Name (start – finish)`, so nothing is ever dropped. The operator's
  ruling 5 (2026-12-02) places it: BESIDE the bar on whichever side it fits (right first, then left), never
  inside; a line of its own under the bar only when neither side has room (lead's reading). Stage D1c makes
  the built fallback (which used 2.2's whole placement order, inside included) do exactly that, measured.
- **G3** a date stands 5 pt from its bar's edge (a link's 4.2-pt head fits in the gap); heads and type tags
  stay advisories (F5 unchanged; ADR-0543's "no label nudge" stands).
- **G4** a `.mpp` task is a milestone when the file's Milestone field says so (drawn at its finish), not when
  its dates are equal; a flagged SUMMARY task is drawn as a bar over its own dates — unless the file ALSO marks
  it Milestone: then it is a milestone (G28) (amended 2026-12-04, ruling 7).
- **G5** Driving Slack follows the engine's SSI-validated default: each task's slack to the target along its
  PREDECESSOR paths, stored dates, working days of the file's project calendar, two decimals. A task with no
  logic path to the target shows nothing on the slide and an em dash in the tables.
- **G6** native `.mpp` needs Java 17+ and the vendored `mpxj` folder beside LODESTAR (or a repository
  checkout / POLARIS² install); an MS Project XML (MSPDI) file needs nothing but Python. The conversion writes
  the file to a private temporary directory that is removed on every path — the README says so.
- **G7** (ruling 3's reading, above). At most six extra fields at once.
- **G8** % complete is shaded on bars only, on the CURRENT shape only; 100 % also draws the existing check.
- **G9** inside a bar every text is set in that bar's CONTRAST colour (4.5:1 or better against what lies
  under it), where 2.2 set white on every hue (3.25:1 on the amber hue in Bright and in print).
- **G10** the record of a schedule-fed slide carries the drawn rows, the selected fields' values and the
  slack values AS EXPORTED — never the logic network. A restore brings the slide back; changing the field
  mapping or the target needs the schedule file again, and the page says so.
- **G11** the `.mpp` controls are LODESTAR's; the two POLARIS² One-Pager pages keep drawing the same slide
  from the same list (their painters draw every new mark) but gain no intake controls.

- **G12** (lead, 2026-12-02, from stage D1) `DATE_AIR = 2.0`: an outside date run that ends an item's extent keeps
  2 pt of air (first-fit unchanged). With the contract's letter (0 pt) the oracle names a date nearer another item's
  shape than its own on 2 of 648 slides; the air costs +15 rows of 16,612, one more EMERGENCY slide, one more row
  left off. `DATE_AIR = 0.0` restores the letter. D1 also widened G2's fallback (a date across the row's own low
  connector, a REMOVED row with no room beside its ghost, its own check or tag on a date) and added `start_w` /
  `finish_w` (ten new layout fields, not eight).
- **G13** (lead, from stage A) driving slack REFUSES rather than guesses: kind `unsolved` refuses every target of
  a file with an undated active task AND a link on a summary task (or a loop). The engine answers some of those;
  Law 2's safe direction. Eight refusal kinds: unknown, summary, inactive, undated, lag, cycle, unsolved, date.
- **G14** (lead, from stage A) LODESTAR reads exactly the files POLARIS² reads: a file `importers/mspdi.py`
  refuses is refused by the reader too, by name (the stage-A reader read some of them when the bad value sat in
  a field it builds no number on). Where the reader refuses MORE than the product (two calendars with one Unique
  ID, a lag over 10^9 minutes, a used calendar's exception date in a form only Python 3.11+ reads), it keeps
  refusing — the safe direction — and says why.
- **G15** (lead, from stage A) an explicit Java pin (`LODESTAR_JAVA`, `SF_JAVA`) that is too old or unusable is
  refused BY NAME, never passed over for another Java. After a good conversion whose private folder cannot be
  removed, the bridge raises (naming the folder) instead of returning the XML.
- **G16** (lead, from the stage-A attack, V-02) the converter and a portable Java are looked for ONLY where the
  operator put them: the environment pins, beside `LODESTAR.pyz` (`mpxj`, `tools/mpxj`, `jre`), the repository
  checkout the archive sits in, and POLARIS²'s install. No walk up through arbitrary parent folders; on POSIX a
  found converter or Java in a folder another user can write is refused by name. (Wording corrected by session 3, from
  the
  code: a found converter and a PINNED Java are refused by name; an UNPINNED Java another user can change is passed
  over — never run — and named only when no later candidate passes.)
- **G17** (lead, from the stage-A attack, V-01) a LODESTAR stopped mid-conversion: SIGTERM leaves no folder and no
  converter; a hard kill (SIGKILL, a closed Windows console) leaves the private folder until the next conversion or
  start, which sweeps it. The README says so.
- **G18** (lead) rounding: every day figure LODESTAR shows is rounded half-up to 0.01, the product's own rule
  (`model/units.py::minutes_to_days`, `ROUND_HALF_UP`): 60 minutes on an 8-hour day shows `0.13`.

- **G19** (lead, 2026-12-02, from the D1 attack) contrast ink inside a bar: three candidates, not two — the view's
  dark label ink, white, and a darkest ink token (`#000000` where the view is light) — and the one with the
  highest WCAG 2 ratio against the bar's fill wins. Measured shortfalls this closes: `#C55A11` (white 4.33,
  black 4.84), `#1F8A8A` (white 4.15, black 5.06), `#1B8B4F` (white 4.33, black 4.85) — the operator's own
  template bar is `#C55A11`. A hue on which no candidate reaches 4.5:1 fails a test by name; it is never
  accepted silently. The palette's hues do not change.
- **G20** (lead) the switch means the whole slide: with `DATE_RUNS = False` every painter paints exactly what
  `main` paints — geometry AND colour. G9 / G19's ink for a NAME set inside its bar applies only while the switch is
  on, in the browser painters as in PowerPoint and PDF (the layout tells the browser which it is).
- **G21** (lead, 2026-12-02, session 2, from D1c's re-check, its note N2) a label's completion check belongs to its
  ITEM, not to the label's text: ADR-0526 draws it "BESIDE the shape on its label's side" — the item's state mark.
  So when a checker asks which shape a label stands nearest, the check counts as its own item's shape and the label
  is its text run (`whose_pdf`'s reading; the oracle took the check as part of the label's run). Measured on the PDF
  of all 648 slides (4,167 one-line labels with a check): this reading puts no label nearer another item's shape;
  the oracle's put one — timeline-056 item 0, a milestone's label, 7.74 pt from DESIGN's diamond vs 8.22 pt from its
  own — IDENTICAL on `main` (2.2): pre-existing, not 2.4's. Stage E brings the oracle to this reading.
- **G22** (lead, 2026-12-02, session 2, at the operator's request "judge every link on the converter's path") every
  link met while resolving a path the JVM may load — the converter's files and folders, a pinned converter, the Java
  — is judged before the real path: its OWNER (another user's link may be replaced by them, in a sticky folder too;
  a link's own mode means nothing) and its folder with every folder above it (`_open_to_others`, as above). The walk
  (`_links_on_the_way`) is the product's own text (#741, ADR-0550's amendment C6): one design in two modules. (Wording
  corrected by session 3, from the code: for the converter and a pinned converter the walk runs as written; for the
  JAVA the bridge resolves the path first and judges and RUNS that real path, so no link is met and none can be
  swapped — the product, which judges the Java as found, walks its links instead. Neither runs a Java it did not
  judge. The walk's text is held identical by `test_the_walk_behind_c6_is_one_text_in_the_product_and_the_bridge`.)

- **Stage B's rulings G23–G37, v2 (after their attack)** (lead, 2026-12-02, session 3). v1 came from five read-only
  maps of the subsystems stage B touches; three skeptics attacked it before stage B built on it — **law2** (numbers),
  **law1** (Law 1, security), **arch** (architecture) — and the lead ruled on what they found. Each ruling is one
  place and the operator's to reverse. The attack's raw output: `<scratchpad>/tasks/wsjo3gmft.output` (its probes:
  `<scratchpad>/agents/attack-b/`); the lead's decisions: `<scratchpad>/drafts/stageB-lead-decisions.md`; the checks
  re-run for this text: `<scratchpad>/contract-v2-checks/` — none of them in the branch. What fell, and where each
  MISSING item went: the list that closes this section. The fields it adds (D3 amended; each default draws nothing, so
  an Excel list's document is unchanged): on `OnePagerItem`, `slack_days: Decimal | None = None` (G23) and `extras` as
  `(field key, shown value)` (G34); on `OnePagerDoc`, `derived: str = ""` (G24),
  `extra_fields: tuple[tuple[str, str], ...] = ()` (G34), `left_out: tuple[tuple[int, str], ...] = ()` (G35),
  `slack: SlackInfo | None = None` (G23) and `schedule_digest: str = ""` (G36), beside D3's `mapping` and `schedule`.
  The operator's rulings 6-11 (2026-12-03) override G23–G37 where they differ, and session 5's maps moved several
  anchors: the text below says what STANDS, each change marked; the readings taken to apply the rulings are G38–G48,
  and G49–G50 came from the attack on the stage-B plan (amended 2026-12-04, attacks SK2-01 and SK2-02).
- **G23** (the pair's slack state) The pair's state — the target's Unique ID and the switches "show driving slack" and
  "show the change from PRIOR", both off until the operator turns them on — is held as IDENTICAL COPIES in both
  documents' `OnePagerDoc.slack` (arch's simpler alternative; its probe: v1's session-held state, put in the shared
  snapshot protocol, makes POLARIS²'s `snapshot()` raise AttributeError on every One-Pager GET and export). Swap keeps
  it by construction; undo, both cache keys and the record already carry the documents (D3's "replaced whole" holds
  again); POLARIS²'s `SessionState`, `OnePagerSession`, `OnePagerSnapshot` and every session double gain NOTHING.
  `SlackInfo`: `target`, `show_slack`, `show_change` (the pair's, identical in both), then that document's own
  derivation — `target_name`, `value(task, "std:Name")` of the target in THAT file ONLY while the target is a DRAWN row
  of that document (its name is on the slide already), shown "Unique ID N (no name)" when empty, never the reader's
  made-up "Task N"; `""` for a target not drawn there (left out by `select()`, or absent), and every carrier and the
  legend then say "Unique ID N" — the page alone may name it from the schedule it holds (G49, the operator's to rule;
  amended 2026-12-04, attack SK2-01); `per_day`, `SlackTable.per_day` (= `Schedule.minutes_per_day`, the
  project calendar's day, the engine's — NEVER `declared_minutes_per_day`); `refusal`, `""` or one of G13's eight
  KINDS, from which the page renders the sentence (no sentence, Unique-ID list or link is stored); `notes`, the
  `(kind, count)` pairs of a new `SlackTable.note_kinds` — kinds `calendar` and `summary`, the two counts today's
  sentences are built from, so stage A's text pins hold — rendered into the page's sentences by ONE function, the one
  a restore calls too, and carried in the record whenever a target is set (G24) (amended 2026-12-04, attack SK1-02:
  "page only" fell — a pair whose path crosses a summary task has a note the record lost, so no round trip could be
  equal; the reader's own `Schedule.notes`, held by 3 of the 29 fixtures, stay the page's, shown from the held
  schedule as the left-out names are, never in a document's compared fields). Each drawn item holds its value AS SHOWN in `OnePagerItem.slack_days`
  (`SlackTable.days(uid)`: 2 dp, half-up; None off the trace; a value that rounds to zero is held as `0.00`, where
  `days()` itself answers `Decimal("-0.00")` for −1 and −2 minutes: G40), for v1's `slack_minutes`. A document's slack
  is
  re-derived WHENEVER the document is derived: a change of the target, of its schedule or of its mapping (new items
  left underived would say "no path"). Swap exchanges the documents and re-derives NOTHING: a side's values and
  refusal depend only on its own file and the target, so swap works on a restored pair too, and v1's "re-check" is the
  new CURRENT's stored refusal (`unknown` when its file lacks the target: nothing drawn). A schedule document loaded
  into a slot takes the pair's state from the other slot's document; an Excel list's document holds none, and nor does
  a Timeline document (driving slack is Compare's, D6). Compare has no per-slot clear today (its "Clear",
  `clear_compare`, empties both slots and the state goes with them); a per-slot clear, if stage C adds one, leaves the
  other document and its copy. COMPARATOR: LODESTAR's slack equals the engine's
  `DrivingSlackResult.driving_slack_days`, two decimals, half-up (G5, G18), never truncated — the operator's ruling 6.
  The product's Path page shows the SAME figure since #743 (ADR-0554, v1.0.306): `web/driving.py::_shown_days` serves
  the two-decimal value and the page's filter compares exact minutes; v2's "`int()` of it (`web/driving.py:291`)" is
  no longer the code. Only the text differs — the grid prints "7.5" where LODESTAR prints "7.50 d": 0 different
  numbers in 7,218,321 synthetic pairs and 59,657 fixture values (map M2, section 5). No product discrepancy is left
  to report; the README carries ADR-0554's sentence (stage F, below) (amended 2026-12-04, ruling 6). Red first: swap
  on a RESTORED pair keeps the target and both switches; a
  mapping change re-derives (a mutant that skips it leaves `slack_days` None); a nameless target in the legend (a
  `task.name` mutant prints "Task N"); a file whose MinutesPerDay differs from its calendar's day (a
  `declared_minutes_per_day` mutant).
- **G24** (the record's number) `session_payload.FORMAT` stays 2 (the Unique-ID format) and `FORMATS = (1, 2, 4)`; a
  new `SCHEDULE_FORMAT = 4` is what `record_format` returns exactly when a list is schedule-derived
  (`OnePagerDoc.derived == "schedule"`; `""` for an Excel list). The refusal lists the three ("this program reads
  formats 1, 2 and 4"; today's `" and ".join` would say "1 and 2 and 4"). Pins that move by name: that sentence in
  `tests/reports/test_session_payload_uid.py` (two) and `tests/lodestar/test_lodestar_restore_api.py` (one), and
  `FORMATS == (1, 2)` in `test_session_payload_uid.py` and `tests/lodestar/test_lodestar_surface_uid.py`. A format-4
  list record keeps today's four keys and adds — ONLY when `derived` is non-empty, so every format-1 and format-2
  record stays byte-equal to 2.2's — `derived`; `lane` and `include` (field keys); `extras` (`[[key, label], ...]`, at
  most six); `values` (G26's eleven cells per drawn row); `left_out` (`[[Unique ID, kind], ...]`, G35); and on Compare
  `slack`: `{target, show, change}` always, and `name` (`""` for a target not drawn on that side: G49), `day` (minutes
  per day), `refusal` (the kind) and `notes` (`[[kind, count], ...]`: G23; amended 2026-12-04, attacks SK2-01 and
  SK1-02) WHENEVER a target is set, whether or not "show driving slack" is on — with the per-row slack cells of `values` (G38; with no
  target, G39) (amended 2026-12-04, rulings 8 and 11). An operator's text is only ever a VALUE, never a JSON key (the
  key `tasks` is never
  written). A format-4 list NEVER restores through `list_from_record` and the sheet parser: G29's positional reader
  rebuilds it, then the per-row values, `derived`, the fields' keys and labels and the pair's state are laid over it;
  a record whose two copies of that state differ is refused by name. A format-4 record over `MAX_PAYLOAD_BYTES` (8 MB)
  is refused AT EXPORT by name, never written to be refused at restore. Round trip, red first: export → restore gives
  documents equal to the live ones field for field (but `schedule`, None after a restore, and `schedule_digest`,
  `""`) — among the pairs, one whose path crosses a summary task (a slack note carried: SK1-02) and one whose target is
  a left-out task (G49) (amended 2026-12-04) — and a second export writes the same record bytes — v1's bytes-only criterion held even where the restored
  ITEMS were fabricated; `tests/reports/test_pptx_libreoffice_interop.py`'s `_slide_of` (every `LodestarState`
  attribute) carries a schedule-fed Compare with a target and both switches through LibreOffice. The RELEASED readers
  — 2.2.1, 2.2.2 and 2.4.0 (`git show 78685917:` / `92d64277:` / `bb33bd23:lodestar/LODESTAR.pyz`, a scratch probe
  under Python 3.10 with `-I`) — are RUN on real 2.5 exports of each kind (the attack ran synthetic format-4 JSON and
  .xlsx on 2.2.x only: "the record is format 4; this program reads formats 1 and 2"); the README says what "LODESTAR
  2.2.x and 2.4.0" do with them (amended 2026-12-04, ruling 10). NOTHING reserves format 3: the 2.3 unit
  (`claude/lodestar-app-updates-q4xos3`) is shelved, a record that says 3 is refused like any other unknown number, by
  today's sentence, and nothing here is reconciled with that unit — if its features return they are rebuilt on top of
  this one (amended 2026-12-04, ruling 9). Edges the record's number leaves open: G45.
- **G25** (pin before change) Before any record code changes, `RECORD_2_2` (the name the 2.3 unit's draft gives the
  same pin) holds byte for byte what the 2.2.2 archive (`git show 92d64277:lodestar/LODESTAR.pyz`, run under
  `python -I`) writes for Unique-ID Excel lists on a Timeline and a Compare slide with links, in all four places a
  record lives: the record JSON, the `payload_tables` output (the LODESTAR, List (restore) and Links (restore) cells),
  `_record`'s settings and the deck's Title-shape description. The oracle is the released program, never this tree
  (QC-1; `RECORD_2_1`'s precedent, derived on the pristine `f9b2a466`): v1 pinned what "this tree" exports — the code
  under change as its own oracle — and only the JSON. Each pin is seen red under ITS OWN one-key mutant before stage
  B's first record edit: the single mutant v2 named (`"derived": ""` written into an Excel list's record by
  `_list_record`) reddens the record JSON ALONE and leaves the sheets, `_record`'s settings and the Title text green
  (measured on the pristine tree, session 5), so the sheets take a mutant in `payload_tables`, the settings one in
  `_record` and the Title text one in `pptx._settings_descr` (anchor moved, session 5). The tree, 2.2.1, 2.2.2 and the
  released 2.4.0 write the same eight carriers today (four per slide, under Python 3.10 with `-I`), and the SIX whole
  exports — PowerPoint, PDF and Excel of a Timeline and of a Compare, a link each — are byte-equal between the
  released 2.4.0 archive and this tree: sub-stage B0 pins those six too, the witness that an Excel list's world is
  untouched (G27, G37) (anchor moved, session 5).
- **G26** (the Excel carrier) Format 4's per-row VALUES go in a new sheet per slot, keyed like `LIST_SHEETS`:
  "Schedule (restore)", "Prior schedule (restore)", "Current schedule (restore)" — eleven columns: row, Unique ID,
  percent, shape, slack (as shown, G34), value 1–6; every cell a string, as the list sheets' are, `""` where none; one
  row per drawn row (G29), none for a left-out task. Eleven fits `RESTORE_COLUMNS = 13`: one read at today's width,
  `RESTORE_COLUMNS` untouched — v1's sixteen columns came back thirteen wide from `read_xlsx_numbered`, silently
  losing value 5 and the sixth pair. The settings sheet carries, per slot and in today's `"{slot} source"` form,
  two-column rows: `derived`, the lane key, the include key, each extra's key and its label, one row per left-out task
  (`<Unique ID> <kind>`), and on Compare the pair's state — the target and both switches always; the target's name (G49) and
  each side's day, refusal kind and slack notes (G23) whenever a target is set (G38) (amended 2026-12-04, rulings 8 and
  11; attacks SK2-01 and SK1-02). Each such
  row stands under a label of its OWN, numbered where a slot has several (the settings sheet is read into a dictionary
  by label and the LAST of equal labels wins), and every restore row is PADDED on reading to its fixed width — six
  cells, eleven — because the sheet writer and `_sheet_rows` both drop trailing blanks, so G29's "F blank" comes back
  five cells wide (map M1, hazard 2; the reading: G44) (anchor moved, session 5). The `List (restore)` sheets keep
  today's form
  (G29's six columns). A values row whose Unique ID differs from the list row at the same row number is refused by
  name. `_is_export_workbook`'s two-column read still recognises a format-4 export: the new sheets are read only in a
  restore (`payload_from_sheets` tolerant on the list-slot path, strict in a restore). Red first: a round trip with
  SIX extras (red at a thirteen-wide read of v1's sixteen); a 2.5 format-4 .xlsx dropped on a list slot answers "That
  workbook is a LODESTAR export…", never read as a list, and without that sentence's invitation to drop its "List
  (restore)" sheet as a list (G45) (amended 2026-12-04, ruling 10); a values row given another Unique ID.
- **G27** (a deck that lost its record) A schedule-fed item's alt text gains `shape` and `percent`, written only for
  such an item (`_ids`' precedent: an Excel list's deck stays byte-equal to the RELEASED 2.4.0's — the dates changed
  the slide since 2.2 — which B0's six export pins hold (anchor moved, session 5)); 2.5's fallback restores them, and
  the released readers, 2.2.x and 2.4.0, ignore them (`_payload_from_deck` reads named keys only)
  (amended 2026-12-04, ruling 10). The painters cannot learn `shape` and `percent` from the layout — `Placed` (35
  fields) and `PlacedCompare` (53) carry neither, and a field added there reddens 2.4.0's census pins (G43; executed:
  three `tests/reports/test_onepager_date_runs.py` census tests red on a sandbox with two fields added) — so the two
  export actions, `onepager_pptx` and `compare_pptx` (the PowerPoint painters' only callers), hand the painters a NEW
  keyword, default None (every byte as today): a per-item mapping built from the DOCUMENTS, by Unique ID (and side on
  Compare), giving each schedule-fed item's `shape` and `percent` (amended 2026-12-04, attack SK1-01). The Title
  settings gain the format-4 marker, `derived: {slot: "schedule"}`, written only when a slot is schedule-derived — by
  `_record` (`web/onepager_actions.py`), which builds those settings; the painter writes what it is handed (amended
  2026-12-04, attack SK1-03). No target, mapping, switch, extra value
  or slack goes into any alt text (law1's constraint, kept — ruling 8's slack data travels in the RECORD, G38). 2.5's
  fallback rebuilds a marked slot as format 4 and
  reads it with G29's positional reader, never the sheet parser (the decisions do not name the path; Law 2's safe
  direction, since the parser's heuristics are what refuted G29), and NAMES what the deck lost ("the extra fields and
  driving slack were in the record this deck has lost"). A released reader (2.2.1 and 2.4.0, executed under Python 3.10
  with `-I` on a synthetic format-4 deck whose record was taken out: attack SK1-05, re-run) restores such a deck's
  bars with its own GENERIC sentence ("Rebuilt from the deck's shapes — its record was gone — …"), never naming what
  was lost; draws a one-day task the file does not mark Milestone as a DIAMOND and a file-marked Milestone that starts
  earlier as a BAR (the shape is lost both ways); keeps the names unless most of them read as dates, when its sheet
  parser takes over (G29's misreading) — as with a 2.5 Excel export's `List (restore)` sheet dropped as a list. The
  README says each, from sub-stage B5's runs of all three archives on REAL 2.5 exports (amended 2026-12-04, ruling
  10; attack SK1-05: "without a word" fell).
- **G28** (a milestone's date, G4) The items keep the file's STORED start and finish, so every table stays true; the
  LAYOUT draws a task the file marks Milestone (`shape == "milestone"`) at its FINISH — diamond and `Name (m/d/yy)`
  label — whatever its start. `OnePagerItem.milestone` becomes
  `shape == "milestone" or (not shape and start == finish)`: a `"task"` whose dates fall on one day is a bar at the
  layout's 3-pt minimum, never a diamond (and so carries both date runs: G41). A Summary the file also marks Milestone
  IS a milestone — the operator's ruling 7 — as in the product's main Gantt, which tests `is_milestone` before its
  summary branch (`web/static/app.js:604`) (amended 2026-12-04, ruling 7). The rule on the property is NOT enough: with
  it alone the released layout draws a Milestone whose start is earlier at its START, both dates in its label, and
  windows and sorts it by its start (executed, session 5; map M1, hazard 3 lists the start-x and date-equality sites
  in both layouts) — sub-stage B3 moves those sites, and "at its finish" is read for everything the layout does with
  such an item (G42) (anchor moved, session 5). In the 29 fixtures' 10,140 tasks: 1,213 one-day tasks not marked
  Milestone, 7 Milestones with an earlier start, 54 Milestones that are also Summaries. On Compare a row with a
  file-marked milestone on either side has NO start delta (finish
  only; missing in every table): `_status` never says START_MOVED for a start no diamond stands at. v1's "the file's
  own start appears only as an extra field" is dropped (G34 offers no Start extra; the tables carry the stored start).
  The product itself splits (law2): THREE views place a milestone at its START — the main Gantt, the finish as its
  label (`app.js:604-609`), the trace timeline (`app.js:1170-1176`, `traceTimelineCell`) and the SRA grid
  (`sra_grid.js:277-279`) — and TWO at its FINISH, the path views (`path.js:587-591`, `driving_path.js:189-194`);
  LODESTAR agrees with the path views (amended 2026-12-04, attack SK1-06: "its two path views" counted two of five
  views; read again here). Where each lands ON SCREEN, and MS Project's own default milestone bar style, are UNVERIFIED
  (nothing rendered; no MS Project here).
- **G29** (the derived rows; v1 REFUTED, see the end) A schedule document is built DIRECTLY from `select()`; its
  `rows` are exactly the tasks `select()` keeps — never a left-out one (the layout may still leave some OFF, as for an
  Excel list) — in the template's six columns: A the lane as `display()` gives it, B the Unique ID, C the name exactly
  as the READER gives it (`value(task, "std:Name")`) — the reader itself strips a name's edge white space (`text()`),
  so nothing is trimmed after it and a name of white space alone reads as NAMELESS; v2's "verbatim, untrimmed" was
  false of the file's own bytes (map M1, F2) (anchor moved, session 5) —, D / E the STORED start and finish as ISO
  `yyyy-mm-dd`, F blank (on the Excel carrier a trailing blank does not survive the sheet: G44); row 1 holds the six
  headings `UID_HEADER_TEXT` names (a string, " · " between them). A format-4 list is read back by a POSITIONAL reader
  with no heuristic
  — no header, layout, Unique-ID-majority, placeholder or date-name test, no trimming, no date swap — so build and
  restore agree by construction; a row it cannot read is a corrupt record, refused by name. An item's `complete` is
  None (F blank); its check is drawn from `percent >= 100` (G8). `select()` also leaves out BY NAME a task with no
  name (`value(task, "std:Name") == ""`; `task.name` cannot tell, the reader makes up "Task N") and a task whose
  stored finish precedes its start: kinds `nameless` and `reversed` (G35). Proof, red first: the population — the 29
  MSPDI fixtures under `tests/fixtures`, with a mapping that selects on every one (include `std:Active`; lane the
  first Text field, else `std:WBS`, else `std:Name`: 2,150 items, at least one per file) — plus hand-built twins the
  corpus cannot supply (the 29 fixtures' 10,140 tasks AS READ hold no blank, edge-spaced, date-like, five-digit or
  placeholder name; in the FILES 219 names carry edge white space, 203 trailing and 16 leading, which the reader
  strips — v2's "10,763 task names" was not the corpus: map M1, F3) (anchor moved, session 5), each red first under
  the mutant it guards: date-like names ("January 2027") and five-digit codes ("45000") on MOST rows — the sheet
  parser (v1; one date-like name alone gives equal items and one note); edge white space, which only a hand-built
  DOCUMENT or RECORD can carry past the reader — a positional reader that trims; a blank name, finish before start —
  a `select()` without the two new kinds; a one-day task — a reader that drops `shape`; placeholder names ("TBD",
  "N/A") on EVERY row, the only case the sheet parser misreads — the sheet parser (map M1, hazard 14)
  (anchor moved, session 5); a pre-2000 date — a writer of m/d/yy, not ISO (law2's two further reds). Stage A's three
  `left_out` pins move by name
  (G35); none of its tests pins a nameless task as selected.
- **G30** (no false sentence about a schedule) A schedule document keeps `uid_column = "B"` — its rows carry the
  column, so every table keeps its Unique IDs (with `""` the Timeline tableset drops that column) — and
  `status_column = ""`. The WORDS switch on `derived == "schedule"` through ONE helper: no sentence a schedule
  document produces cites a spreadsheet column, "the status column" or "a list carries no calendar"; it says "the
  schedule's Unique IDs" / "100 % complete". LODESTAR gets its own Compare explainer (`COMPARE_EXPLAINER` is built at
  import and POLARIS²'s chrome shares it: G32's base-plus-addition). Red first: a census renders every sentence
  function with a schedule document, live and restored, and finds no "column X", "status column" or "carries no
  calendar"; a mutant that bypasses the helper in one function goes red by that function's name.
- **G31** **(amended 2026-12-04, session 6, the lead's ruling: a slot's generation is taken as the request BEGINS,
  before a byte of its body is read, so a schedule whose slot changed while its body arrived is refused with the
  slot-moved sentence, never committed over what the analyst loaded meanwhile — built in f9bbc3e7.)** (intake, LODESTAR's alone — G11) The sniff and the dispatch live in LODESTAR-only code (`lodestar/server.py`
  or a module only it imports); POLARIS²'s intake and the shared readers keep their Excel-only behaviour. Kinds by the
  first bytes: `PK\x03\x04` → today's .xlsx path; the OLE2 magic → refused by name as an old Excel (.xls) file when
  its directory (read with std-lib `struct`, never written to disk) holds a `Workbook` stream, else the bridge ONLY
  when its root CompObj names a ProgID MPXJ reads and otherwise refused by name, nothing written (G46 e; amended
  2026-12-04, attack SK2-08), then `read_mspdi`; a first non-space character `<` in UTF-8, or a UTF-16 or UTF-32 MARK (law1's addition) →
  `read_mspdi`, which reads or refuses by its own rules (a DOCTYPE, a non-`Project` root, a UTF-16 mark: each by
  name); `<\0` / `\0<` with NO mark is refused BY THE SNIFF, by name — v2 sent it to the reader "which refuses it",
  and that was false: the reader READS a UTF-16 file with no mark and garbles its non-ASCII text without a word
  ("Café" comes back as other characters), as the product's importer does (map M2, G31-07, re-executed in session 5;
  the reading and the product's side of it: G46) (anchor moved, session 5); anything else → a sentence
  naming .xlsx, .mpp and .xml (today's "not a valid .xlsx" is false once the slot invites a schedule). Body caps are
  fixed per route before a byte is read: the list routes 64 MB plus framing, risks and restore 20 MB plus framing; an
  .xlsx over 20 MB is refused after the read by today's sentence; a 413 names its route's cap. Pins that move by name
  in `tests/lodestar/test_lodestar_server.py`: the one-cap constant `_UPLOAD_BODY_CAP` and the six body-cap tests (v2
  said five pins) — and, v2 did not count them, the TEN uploads to a list route that are not a zip, in six test
  functions of four files, which a sniff-first dispatch answers differently: five functions move, one holds (a PDF on
  a list
  slot must keep its "Restore a slide" pointer, so the sniff knows `%PDF-`: G46); map M2's census names each
  (anchor moved, session 5).
  The 64 MB is the XML's: the page and the README say a
  .mpp is refused when its XML passes it (the reference files: `Large_Test_File.mpp`, 9,713,664 bytes, gives
  22,970,660 of XML; `Large Test File Leveled.mpp`, 9,401,344, gives 23,757,515 — v2's "9.7 MB → 23.8 MB" paired one
  file's size with the other's XML) (anchor moved, session 5). ONE schedule upload at a time — its
  multipart parse, conversion and XML parse: a body over today's `UPLOAD_BODY_CAP` takes the gate BEFORE it is read,
  any other once the sniff says schedule, never waiting (G46 g); an .xlsx never holds it past its read; a second
  schedule upload meanwhile is refused by name (amended 2026-12-04, attack SK2-09: a gate before EVERY list-route
  body refused an .xlsx dropped on one slot while the other's .mpp converted, up to 180 s — a regression on 2.4.0).
  The work runs outside the session lock but ON the request thread, whose errors are silenced (`handle_error`,
  `log_message`): no worker thread, so no default `threading.excepthook` traceback quoting content. The bridge takes
  its own lock in `convert()` BEFORE `capability()` (itself a JVM) and `_private_dir()`, re-checks `_STOPPED` once it
  holds it, and refuses a second conversion by name rather than queue one whose input waits on disk (law1's
  correction; the decisions do not place the lock). It polls the converter's output and stops it once past
  `MAX_SCHEDULE_BYTES`, refused by name (today the size is read only after the JVM exits: up to 180 s of writing).
  Each slot carries a generation number: a result whose slot changed while it was read — by ANY committed action that
  replaces the slot's document: a clear, swap, load, restore, the example, an undo or a redo (v2 named the first four;
  `/api/preview` works on a copy and commits nothing: map M2, G31-20) (anchor moved, session 5) — is refused by name,
  never committed last-wins (law1's correction; the decisions are silent). A TASK CAP is
  a named extra refusal (G14's safe direction), and with it an ELEMENT cap counted inside `_parse_document`, since a
  crafted `<Project>` of tiny non-task elements escapes a task cap (law1's correction; the decisions name the task cap
  only); both values come from stage B's measurement (UNVERIFIED).
- **G32** (LODESTAR's own words; held) LODESTAR's empty state and help invite `.mpp` / `.xml`; POLARIS²'s stay
  Excel-only and keep their pins (substring pins in `tests/web/test_onepager_page.py`; `COLUMNS_HELP`'s pin reads
  POLARIS²'s own constant). The "ONE copy" sentences become a shared base plus LODESTAR's addition — for
  `EMPTY_SENTENCES[0]` the change falls mid-sentence ("drop an Excel list"), so the shared base is that sentence's
  head only — and the "ONE copy" comments in `web/onepager.py` and `web/onepager_compare.py` are reworded to match.
- **G33** (the stopped page) "Everything it held was in memory and is gone" is said only when true:
  `mpp_bridge.stop()` returns the folders it could not remove (today it returns None and never looks after `_remove`,
  whose own contract is "every caller looks afterwards"); the stopped page is sent after `stop()` has run and names
  each such folder with what to do, as `_discard`'s sentence does (a copy of the schedule is still in it: delete that
  folder by hand); today's sentence only when there is none. Red first: a removal that fails (`rmtree` made a no-op),
  where today's page says "gone". `__main__`'s docstring ("…or Quit… every further signal is muted") is TRUE of
  today's code, where v2 called it false: today the server never calls `stop()` (it does not import the bridge); the
  stopped page is sent first and `main()` runs `stop()` afterwards on the main thread with its clean-up marked begun,
  so a Ctrl+C that lands in it IS muted (map M2, G33-07;
  `test_a_ctrl_c_during_a_clean_up_that_quit_began_cannot_cut_it_short`
  pins it). It is G33's own change — the server calling `stop()` BEFORE it answers — that puts a `stop()` on the
  request thread; the docstring is reworded only then, to what the changed program is MEASURED to do (G47)
  (anchor moved, session 5).
  Every LODESTAR test runs with a fresh `_STOPPED` and
  `_LIVE` — one autouse fixture in a new `tests/lodestar/conftest.py` (today only the bridge's own fixture resets
  them) — so an in-process `/quit` cannot make a later test's conversion answer "LODESTAR is stopping" (arch's
  correction, made general); red first: a `/quit` test then a conversion test in one process, without the fixture —
  a pair that is GREEN on today's tree (an in-process `/quit` does not touch the bridge: map M2, G33-12), so it is
  written and seen red only AFTER the server calls `stop()`, and the fixture is added after that red
  (anchor moved, session 5).
- **G34** (the tables) WHENEVER a target is set, the slack VALUES, the target's name and each side's day and refusal
  kind fill their table columns (the drawers' included) and leave the program in the record and in every export,
  whether or not "show driving slack" is on — the operator's ruling 8 ("when you export I want all the data"), scoped
  by ruling 11 to the slack data: for everything else G7 and G35 stand. The switch governs what the SLIDE draws (G38;
  with no target set, G39); the record always carries both switches and the target's Unique ID
  (amended 2026-12-04, rulings 8 and 11).
  Values leave AS SHOWN — working days, 2 dp, half-up (G18) — never minutes, and a zero is `0.00`, never `−0.00` (G40).
  The change is the difference of the two SHOWN values (`delta_days` over `SlackTable.days`), so was + change = now on
  the page; −0.00 becomes 0.00; on the slide and in the drawer it always carries a sign, `+` or `−` (U+2212), and
  `+0.00` when there is no change — `format_days` (an ASCII minus, no plus) and the drawer's int-only `_signed` each
  gain a 2-dp signed form, and D6's `-3.00 d` is written `−3.00 d`. Excel writes plain floats under General (12.0
  shows "12"): no number format, the shared writer (`reports/xlsx.py`, two styles) unchanged — v1's "0.00" is dropped.
  Missing: an em dash in a drawer, an EMPTY cell in Excel. Columns, after the existing Compare columns and naming
  their unit: "Prior driving slack (working days)", "Current driving slack (working days)", "Driving slack change
  (working days)" (current − prior; missing across day lengths, G35). A REMOVED row (prior only) draws no slack run on
  the slide, and its tables show the prior value with current and change missing; an ADDED row shows its value and no
  "was" (the decisions are silent; no figure the current schedule does not hold). Extras: a "Prior <label>" / "Current
  <label>" column PAIR per selected field of the CURRENT slot, appended after the existing columns (ADR-0545's
  precedent); the prior's value where the prior's mapping selects the same field KEY, else missing. Items carry EVERY
  selected field as `(field key, shown value)`, `""` where the task stores none (D3's `extras` amended), the labels
  once per document (`OnePagerDoc.extra_fields`: key and label in selection order), so the pairing survives a restore.
  The standard fields every table shows (Unique ID, Name, Start, Finish) are not offered as extras. A schedule
  document's tables drop the row columns — "Row" in LODESTAR's drawers, "Source row" / "Prior row" / "Current row" in
  the shared tablesets: a row of a sheet the operator never saw (and no SENTENCE about a schedule cites one either:
  G48) — and keep the Unique ID column; where a table HAS a complete column it answers from `percent >= 100`, as the
  slide's check does (G8), never "—" beside a drawn check (law2's MISSING item; the decisions are silent) — LODESTAR's
  two drawers and the shared Compare tableset have one, the shared Timeline tableset (`onepager_tableset`) has none
  and gains none (map M1, F4) (anchor moved, session 5). A change of slack alone is not a change-log entry (D6).
  Scope: LODESTAR's drawers
  and the shared tablesets; POLARIS² never holds a schedule document.
  **(The LEAD's reading, taken in session 6 and written here by session 7, 2026-12-04; the operator may overrule
  it.)** "The target's name and each side's day and refusal kind fill their table columns" is read as PER-DOCUMENT
  facts, not per-row ones: each leaves once per document — in the record's `slack` object and in the Excel carrier's
  settings rows (`"{slot} slack target"`, … : `reports/session_payload.py`, built by sub-stage B4, `e5f8725a`) — and
  fills NO per-row column, since a column repeating the same name, day and kind on every row would say nothing a row
  owns. The per-row columns are the three slack columns alone — prior, current, change — built by sub-stage B6
  (`cdd083cc`: `reports/onepager_compare.py`). The alternative, if the operator wants it: three more columns in the
  drawer and the Excel export that repeat the target and each side's day on every row.
- **G35** **RULED 2026-12-04 (ruling 14): the duration extras keep 2 decimals; no veto.** (stage A's API at the edges) The studio offers Text1–Text30 for the swimlane and Flag1–Flag20 for the flag;
  `select()` stays general. G7's six-field cap is enforced where the mapping is built (a seventh is refused by name).
  A schedule item's `percent` is the task's stored % complete (0 when the file stores none, MS Project's own 0 %);
  `None` still means an Excel list. `Selection.left_out` becomes a tuple of `(uid, name, reason)` — `name` is
  `value(task, "std:Name")`, printed "(no name)" when empty; reasons `lane`, `undated`, `inactive`, `nameless`,
  `reversed` (amended 2026-12-04, ruling 13: a sixth reason, `project` — the project summary task, Unique ID 0, whose
  `name` is held as "" under every reason it carries, so the Title never enters a selection; the page shows it by its
  reason, "Unique ID 0 — the project summary task", never "(no name)", which would be false, and never the Title) —
  and stage A's three `left_out` pins move by name (`tests/reports/test_schedule_read.py`:
  `test_a_task_or_status_date_this_reader_does_not_read_is_said_never_passed_over`,
  `test_select_takes_the_flagged_tasks_and_names_every_one_it_leaves_out`,
  `test_an_inactive_flagged_task_is_left_out_for_that_alone`). The document keeps `left_out` as (Unique ID, kind); the
  PAGE names each task (Unique ID, name, reason) from the document's schedule while it holds one (after a restore:
  Unique ID and reason, the names needing the file again); a document's `problems` / `notes`, the record and every
  export carry counts and Unique IDs only ("2 flagged tasks left out: Unique ID 809 (no swimlane value), …"). "Left
  out" (by `select()`) and "left off" (by capacity or the window) stay distinct terms in the code. A flagged task LEFT
  OFF leaves today by lane, name and dates — the slide's notes, the PDF's page, the Excel export, the record — and
  stays so until the operator rules (G50; amended 2026-12-04, attack SK2-02: this line said "rightly", but ruling 8's
  paragraph above asks after "the names of flagged tasks left off the slide" under G35's left-OUT rule, the two terms
  crossed — that paragraph is the operator's and stands as written; G50 asks). `doc.sheet` is "Schedule" and
  `doc.source` the upload's file name; the schedule's Title, Subject, Author, Company, Manager, Category, Keywords and
  Comments, and the project-level Name, never enter a document, record, sentence or export, and its title never
  prefills the slide's (amended 2026-12-04, attack SK2-05: the census, by length only, found Author in 5 fixtures,
  Company in 6, Manager in 5, Category in 5 and the project Name in all 29). Red first: a test greps every carrier's
  bytes — the PPTX's members (notes and alt text included), the PDF (its attachment included), the XLSX's sheets — for
  a left-out task's name, an undrawn target's name (G49) and every one of those properties, set to SENTINELS in a
  fixture built for it (red under a mutant that writes the left-out names into `doc.problems`, and under one that puts
  the Author into a sentence). Two units (Law 2): the slack change between files whose project
  calendars count a day differently is not computed — missing, the note naming both day lengths — and the slide then
  shows no "was" figure either (law2's correction, its omit option; the decisions are silent); a duration extra across
  files whose days differ (`display()`'s day) is shown in each file's own unit, named. Extras display with stage A's
  `display()` (the declared day, 2 dp: 900 minutes on an 8-hour day is `1.88 d`); the ADR names the difference from
  the product's tables (the calendar's day, 1 dp: 1.9). It is a NAMED exception to Law 2's "the same figure as the
  product" — the same minutes on another day (the declared one against the calendar's) and to another precision and
  rounding; on one 8-hour day: 1.88 against 1.9, 1.04 against 1.0, 6.25 against 6.2 (executed; the product rounds a float half-to-even, `round(…, 1)` in `web/driving.py:314-316`, LODESTAR a Decimal
  half-up) — and STAGE-RULES' Law-2 line names it too, the lead's edit (amended 2026-12-04, attack SK1-07). A second slot's mapping is reused by FIELD ID (MS Project's
  fixed constants) — UNVERIFIED for MS Project's own XML (the corpus is MPXJ-written).
- **G36** (memory and caches) `OnePagerDoc.schedule` is `compare=False, hash=False, repr=False`; equality and both
  cache keys use `OnePagerDoc.schedule_digest`, the SHA-256 of the UPLOADED bytes (the .mpp itself: MPXJ's XML is NOT
  deterministic — two conversions of one file differ in `<CurrentDate>`, the conversion's clock, 8 bytes of
  22,970,660: map M2, G36-06) (anchor moved, session 5), kept in memory only — never in a record, export or sentence,
  and `repr=False` like the schedule (a repr reaches assertion messages and logs); sub-stage B5's carrier census greps
  for both documents' digests, red under a mutant that writes one into the record (amended 2026-12-04, attack SK2-06:
  "never exported" had no test).
  Schedules are interned by
  digest: an upload whose digest matches a held Schedule reuses that object (otherwise every re-upload makes a new
  one, and History keeps 60 captures by reference). At most FOUR distinct schedules live across the undo history —
  counted over everything that can hold one: the session's three slots, `History`'s past AND future, and the
  documents inside both layout-cache keys (a hit keeps the FIRST key's document alive today: executed, session 5)
  (anchor moved, session 5); a
  capture past that keeps its documents and drops their schedule ("needs the file again", as after a restore).
  `cached_layout` stores the key on a hit. Stage B measures (UNVERIFIED): 60 alternating re-uploads of the largest
  MSPDI in both slots, and a crafted file at the cap. Known from session 5's sandbox, for one 22,970,660-byte MSPDI
  (2,126 tasks): the `Schedule` it reads RETAINS 22.9 MB; 60 alternating re-uploads keep 60 distinct schedules alive
  without interning and 2 with it; an equal re-derivation compares equal in 0.05 ms because the schedule is not
  compared (a compared one: 13.8 ms).
- **G37** (bytes almost nobody pins; held) Any change to the PDF's attachment description (`ATTACHMENT_DESC`: "lists,
  logic links, risks") or the custom XML part's constants needs a byte pin WITH a payload first: the switch-OFF pins
  carry none. v2's "bytes nobody pins" was half true: the part's `format="1"` and its namespace ARE asserted with a
  payload (`tests/reports/test_pptx_roundtrip.py::test_the_record_round_trips_through_the_custom_xml_part`), while
  `ATTACHMENT_DESC` is pinned by nothing — until sub-stage B0's six whole-export pins, taken with a payload from the
  released 2.4.0 archive, which hold every byte of both (map M1; G25) (anchor moved, session 5). The part's
  `format="1"` is the PART's format, not the record's, and is never bumped to 4. Stage B changes neither.
- **The readings taken on 2026-12-04, G38–G50** (G49 and G50 by the reviser of the plan's attack; G38–G48 by the
  planner, session 5: each is a NEW reading that applying rulings 6-11,
  or a FALSE row of the maps, forced; each one place, cheap to reverse — until ruled, stage B builds them as written
  and says so in the ADR). WHO rules (amended 2026-12-04, attack SK2-11: this header said "the operator's" while G43,
  G44 and G47 said "the lead's"): the OPERATOR — G38, G39, G41, G49 and G50, each about what leaves the machine or what
  the slide shows; the LEAD — G40, G42, G43, G44, G45, G46, G47, G48 and every amendment marked "attack SK".
- **G38** **RULED 2026-12-04 (ruling 12): the default stands.** (what leaves with "show driving slack" OFF: the reading of rulings 8 and 11) With a target set, the DATA
  always leaves and always fills the tables: the slack value of every drawn row, the target — its Unique ID, and its
  name in that file only while it is a drawn row there (G49; amended 2026-12-04, attack SK2-01: "a task that need not
  be on the slide" sent a left-out task's name out, against ruling 11) — each side's day, refusal kind and slack notes,
  and both switches. They
  travel in the record's three carriers (the JSON in the PowerPoint's custom part and in the PDF's attachment; the
  Excel export's restore and settings sheets) and fill the three slack COLUMNS of the Excel export and of the DATA
  drawer. The switch governs the PAINTING alone: the slack run beside each item and the legend's target entry — on the
  page, on the PowerPoint's slide and on the PDF's page. So a PowerPoint or a PDF exported with the switch off carries
  the slack in its record and shows none on its slide. Nothing of slack goes into any alt text (G27's limit stands).
  The alternatives: an export ALWAYS draws the slack (the switch being the page's alone); or the target's NAME leaves
  only while shown.
- **G39** **RULED 2026-12-04 (ruling 12): the default stands.** (what leaves with NO target set) No target, no slack data: no slack column appears in any table and no value
  in any record; a schedule-derived list's record on Compare still carries `slack: {target: null, show, change}`, so
  both switches survive a restore. A pair that stops being two schedules — an Excel list loaded beside a schedule that
  holds a target — keeps the state in the remaining schedule document (a schedule loaded again takes it up: G23), with
  that side's own values in its column and its record, the other side's and the change missing, and nothing drawn (D6
  needs both lists to be schedules). In such a mixed pair the target may be CLEARED — the state lives in the schedule
  document, and a clear only empties it — but never SET: a set is refused by name (amended 2026-12-04, attack SK2-07:
  refusing the clear too left a state no control could empty). The alternative: the target is cleared when a slot
  stops being a schedule.
- **G40** (zero is 0.00: from ruling 6 and ADR-0554's sentence) A slack value that rounds to zero is `0.00` wherever it
  is shown or carried — slide, drawer, Excel cell, record — never `−0.00`. `SlackTable.days()` answers
  `Decimal("-0.00")` for −1 and −2 minutes (map M1, hazard 4; the product's `_shown_days` normalises the same case),
  so the value is normalised ONCE, where it becomes `OnePagerItem.slack_days`. In the record a value is its
  two-decimal TEXT (G26: every cell a string); a `Decimal` never reaches `json.dumps`.
- **G41** **RULED 2026-12-04 (ruling 12): the default stands.** (a one-day task that is not a milestone: from ruling 1 and G28) Such a task is a bar at the 3-pt minimum, and
  a bar carries its start date on the left and its finish date on the right: the SAME date twice, which is what the
  released layout draws for it (executed, session 5) — 1,213 of the fixtures' 10,140 tasks. The alternative: one date
  for a bar whose two dates are equal.
- **G42** (a file-marked milestone IS its finish: from ruling 7 and G28) Wherever the LAYOUT asks when such an item is
  — its x, the one date in its label, whether the window holds it, where it sorts and packs, the date its status
  colour is judged on — the answer is its stored FINISH; its stored start stays in the item and in every table. A
  Compare row with a file-marked milestone on EITHER side has no start delta (today `row_changes` gives one when only
  ONE side is a milestone). In the fixtures 7 Milestones start before they finish and 54 are also Summaries. The
  alternative: window and sort by the stored span.
- **G43** (this unit's layout fields; the lead's to confirm) `ADDED_2_4` is a RELEASED name: it lists what the dates
  added, and 2.4.0's census pins hold it. Stage B adds NO layout field (`Placed.milestone` and `Placed.done` already
  carry what G28 and G8 need); the fields stage D2 adds (D6's `progress`, `progress_x`, the runs of the extras and of
  the slack) go in a new tuple, `ADDED_2_5`, stripped beside `ADDED_2_4` wherever a digest strips; the pristine a
  switch-off population is compared with is the released 2.4.0 (`bb33bd23`).
- **G44** (the Excel carrier's widths and labels; the lead's to confirm) The positional reader PADS a format-4 list
  row to six cells and a values row to eleven, on every carrier, and refuses a LONGER row by name: the sheet drops
  trailing blanks, so "no heuristic" cannot mean "the cells as written" (a five-cell row's record is 414 bytes against
  420). A slot's settings rows are labelled apart — `"{slot} extra 1 key"`, `"{slot} extra 1 label"`,
  `"{slot} left out 1"`, … — because equal labels collapse to the last.
- **G45** (the record's edges; one place each) (a) A record that says format 4 and holds no schedule-derived list, and
  a list that carries `derived` under format 1 or 2, are each refused by name, never repaired. (b) The number itself is
  a WHOLE number at both doors: the sheet door reads the cell with `float()`, passes a whole one on as an int ("4.0"
  is 4) and any other finite one as it is, and `check_format` refuses it by today's sentence ("the record is format
  4.9; …") — never `payload_from_sheets`, by which a list slot recognises an export (`_is_export_workbook`); a cell
  that is no finite number keeps today's "the settings sheet names no record format" (amended 2026-12-04, attack
  SK2-04: "pinned as found" fell — no test pins it, and today "2.9" RESTORES as format 2, executed; and the
  reviser's own, executed: "inf" or "1e400" raises OverflowError past both doors' `except PayloadError` into the
  server's generic 500, on the restore and on a list slot, in the released 2.2.1, 2.2.2 and 2.4.0 too). (c) A task left out for two reasons carries BOTH — one `left_out` entry per
  (task, reason), as `select()` names it under each today — and every count is of distinct tasks. (d) A format-4 export
  workbook dropped on a list slot is told "…drop it on “Restore a slide” to bring its slide back." and no more: the
  sentence's tail ("or drop its “List (restore)” sheet as a list of its own") would send a schedule's rows through the
  sheet parser (G29).
- **G46** (intake's edges; one place each) (a) UTF-16 with NO mark is refused by the sniff, by name: the reader and G14
  are untouched, the refusal is LODESTAR's alone and the safe direction (Law 2). That POLARIS²'s importer reads such a
  file and garbles its text is a PRODUCT defect, reported to the operator separately and not fixed in this unit.
  (b) The sniff knows `%PDF-`, so a PDF on a list slot keeps its pointer to "Restore a slide" (a PowerPoint is a zip
  and takes today's path). (c) An upload to a path that is no upload route is refused BEFORE its body is read (today it
  is read whole, then answered 404). (d) A refusal names its own route's kind and cap (today every route says "List"
  and the one cap). (e) An OLE2 file whose directory holds `Workbook` or `Book` is an old Excel file; one that holds
  `EncryptedPackage` is a password-protected Office file, and is told so; any other goes to the bridge ONLY when its
  root `CompObj` stream — read through the mini-stream and mini-FAT where it lives — names a ProgID MPXJ's
  `MPPReader` reads (`MSProject.MPP8`, `.MPP9`, `.MPP12`, `.MPP14`, `.MPT8`, `.MPT9`, `.MPT12`, `.MPT14`,
  `.GLOBAL9`, `.GLOBAL12`, `.GLOBAL14`), and is otherwise refused by name with nothing written to disk (amended
  2026-12-04, attack SK2-08, re-run: "any other goes to the bridge" wrote a .doc to disk as `input.mpp`, 9,216
  bytes, and started a JVM before MPXJ refused it. Executed by the reviser: all 29 tracked .mpp carry
  `MSProject.MPP14` read that way, where a raw byte search finds it in 25; scratch copies with the ProgID altered to
  `MPP15` or to Word's are refused by MPXJ, the original converts). Real .doc / .ppt / .msg files stay UNVERIFIED
  (none here). (f) A slot's generation moves on every committed replacement (G31), is
  not undone (it stays out of `lodestar_history.CONTENT`) and is not part of the slide (if it is kept on the session,
  `_NOT_THE_SLIDE` names it; on the server beside the gate, nothing needs to: sub-stage B8 takes the smaller change).
  (g) A body LARGER than today's `UPLOAD_BODY_CAP` (20 MiB plus framing) takes G31's gate before it is read, so at
  most one such body is held at a time (today any number of 64 MiB bodies could be held outside a gate taken later:
  map M2, H4), and a second one meanwhile is refused unread, as an over-size one already is. A body within today's cap
  is read as today and takes the gate — without waiting, refused by name when it is held — only once the sniff says
  schedule (amended 2026-12-04, attack SK2-09: the gate before EVERY list-route body refused an .xlsx dropped on one
  slot while the other's .mpp converted). The server's docstring ("a client that stalls or trickles its body holds up
  only itself") is reworded for the larger bodies, whose gate a trickling client holds up to `BODY_DEADLINE_S`
  (amended 2026-12-04, session 6, measured by B8's verifier and B8-fix: up to about `BODY_DEADLINE_S` + `TIMEOUT_S`,
  90 s as shipped — the deadline is checked as each chunk lands, so a read already waiting when it passes waits out the
  socket timeout first; a client that falls silent mid-body is answered with a generic 500, not 408: pre-existing, B10
  or stage E).
  Bodies within today's cap stay unbounded in number, on the restore and risks routes and as .xlsx lists, as in
  2.4.0: sub-stage B10 measures them and the lead rules (attack SK2-14).
- **G47** (Quit as built; the lead's to confirm) On `/quit` the server calls `mpp_bridge.stop()` and THEN sends the
  stopped page; `main()`'s own clean-up still runs afterwards and finds nothing left to do. The page names every
  folder still on disk: those `stop()` could not remove AND those a FINISHED conversion could not remove earlier,
  which the bridge today drops from `_LIVE` and forgets once it has told that one upload (map M2, H2) — the bridge
  REMEMBERS them until they are gone. A folder's name is shown escaped and the page still requests nothing. `/quit`
  stays behind the session lock (its wait is measured with the task cap). The docstring follows the measurement (G33).
  EVERY way out names what is left, not only Quit: `main()` prints, in `_discard`'s sentence, each folder its own
  `stop()` returns — on the Ctrl+C path too, where today it discards the return and prints "LODESTAR stopped." over a
  copy of the schedule still on disk (attack SK2-03, re-run with `rmtree` a no-op) — and the docstring's "…is gone"
  says "…is gone — unless a folder is named on the way out". A console closed outright prints nothing: the README says
  so, and that the sweep at the next start (`mpp_bridge.sweep`) removes such a folder once it is old enough. The output
  watch polls on the CALLING thread — `communicate()` with a short timeout, in a loop — and adds no thread (attack
  SK2-13: the thread model was unstated) (amended 2026-12-04).
- **G48** ("row N" in a schedule's sentences) No sentence a schedule document produces says "row N" — the row of a
  sheet the operator never saw, G34's reason for dropping the row columns; it says "Unique ID N". G30's census gains
  the pattern beside "column X", "status column" and "carries no calendar".
- **G49** **RULED 2026-12-04 (ruling 12): the default stands.** (the target's name; the OPERATOR's to rule; from attack SK2-01, re-run) The driving-slack target may be ANY
  task of the CURRENT schedule, a left-out one included — and its name, taken as G23 first wrote it, left the machine
  in the record, the Excel settings and the legend, where ruling 11 lets a left-out task leave by count and Unique ID
  only (G35). The SAFE default stage B builds: the name leaves only while the target is a DRAWN row of that document —
  drawn implies named on the slide already, so nothing new leaves — else every carrier and the legend say "Unique ID
  N", and the page alone may name it from the schedule it holds. Open question for the operator: may the name of a
  target that is not on the slide leave with an export? Red first (sub-stage B2): a left-out target with a SENTINEL
  name, grepped in every carrier (B5's census), red under a mutant that takes the name whatever the target.
- **G50** **RULED 2026-12-04 (ruling 12): the default stands.** (flagged tasks LEFT OFF; the OPERATOR's to rule; from attack SK2-02) A flagged task that `select()` keeps but
  the layout leaves OFF — by capacity or the window — leaves today by lane, name and dates in the left-off
  sentences (built in `reports/onepager.py` — its left-off line and `left_off_note` — and `reports/pptx.py::
  left_off_text`), and as a row of the record and the Excel export. Ruling 8's paragraph asks after "the names of flagged tasks left off the slide"
  under G35's rule for tasks left OUT, and ruling 11 answers for left-OUT tasks; whether that answer covers the
  left-OFF ones is the operator's. The default stage B builds: today's behaviour, unchanged — narrower would drop rows
  from the record and the Excel export, and a restore then rebuilds a different slide — except that a schedule's
  line says "Unique ID N", never "row N" (G48). Sub-stage B11's census covers a schedule slide that leaves rows off.
  Open question for the operator: may a flagged task left off the slide leave by name?
- **G51** **RULED 2026-12-04 (ruling 13): (a) — task 0 is left out by `select()`, named on the page only.** (task 0, the project summary; the OPERATOR's to rule; found by stage B2, 2026-12-04) MPXJ writes task 0 —
  the project summary task, which the product's importer and stage A's reader both treat as a summary (`uid == 0`) —
  with the schedule's Title as its NAME (19 of the 29 MSPDI fixtures). `select()` draws a flagged summary, so a
  flagged task 0 is drawn BY NAME and the Title enters the document, the slide and every export, where G35 says the
  Title never enters a document, record, sentence or export. Stage B2's test population (`std:Active` as the flag)
  draws it in 9 of the 29; a real mapping draws it only where the operator's flag is set on the project summary task.
  Open question for the operator: may a flagged project summary task be drawn, by its name (the Title)? (a) Left out
  by `select()` under a reason of its own, named on the page only — the safe default for Law 1; (b) drawn by name, as
  any flagged task — the operator chose to flag it; (c) drawn, but labelled "Unique ID 0". Nothing is built for it
  until it is ruled; the lead's recommendation is (a): G35 names the Title explicitly, and a bar spanning the whole
  project is rarely what a One-Pager's swimlanes are for. UNVERIFIED: whether MS Project's own XML (not MPXJ's)
  names task 0 the same way.
- **R-L1 — RULED by the lead, 2026-12-04 (session 7), as the operator asked ("rule the Law-1 question on the GET
  routes before you build the target picker"); the operator may overrule it.** It closes the law1 MISSING item below
  ("the GET routes and the target picker: OPEN"). The facts are map C-M2's and attack SKC1's, executed on the released
  2.4.0 archive and on this tree (`wip/notes/session7/maps/C-M2.md`, `plan/attack-law1.md`); the full text the briefs
  build to is `wip/notes/session7/plan/STAGE-C-PLAN.md` section 2.1. In short:
  (1) **No per-session key in 2.5.0.** POLARIS² and LODESTAR 2.2-2.4 serve their pages to any local program that
  passes the Host gate, and neither has a per-session secret; a key (a one-time launch key exchanged for a cookie,
  required on every route) changes the launch flow, a second launch and every test that talks to the server: it is
  offered to the operator as a unit of its OWN after 2.5.0.
  (2) **No standing list of the schedule's tasks is ever served.** The target is a TYPED Unique ID — the page then
  names that one task — or one of the rows the CURRENT schedule selects, whose names are on the slide already. D5's
  "a list of the CURRENT schedule's tasks to pick from" is narrowed to those rows; no search by name in 2.5.0.
  PAGE-ONLY, never in an export, the record, a log label, a print or a sentence that leaves: the names of flagged
  tasks left out (G35), the name of a target that is not drawn (G49), the labels of the schedule's fields.
  (3) Every response that carries content says `Cache-Control: no-store` (the handler's default, pinned).
  (4) **The exposure is named whole, in plain words**, to the operator and in the README and the ADR: while LODESTAR
  runs, another program on the same computer — or another person signed in to it — can read the page and every
  export, load a file of its own, change the slide and stop LODESTAR; LODESTAR itself sends nothing to any network,
  but the BROWSER has features of its own that can send what a page shows or what is typed (in Microsoft Edge: Find
  on page's related matches, Translate, writing assistance, the assistant sidebar — UNVERIFIED on the operator's
  machine). The README's "It serves its pages only to this computer's own browser" is false since 2.2.1 and is
  corrected in 2.5.0.
  (5) The page opts out wherever the web has an opt-out (`translate="no"`, no autocomplete, spell-check or writing
  suggestions on its text boxes). (6) On Windows LODESTAR stops setting `SO_REUSEADDR` (a second bind succeeds there,
  from another account too: Microsoft's documentation; UNVERIFIED until the test build). (7) The page-only names are
  not printed: pinned by a test, with scripting on and off.
- **What fell in the attack** (v1, attacked 2026-12-02; "re-run" marks a check run again for this text):
  - **G29 REFUTED** (law2, arch; re-run): rows written as v1 ruled re-read to the same items on the corpus, not off
    it. Through `list_from_record`, the real restore door, three date-like names of four ("January 2027", …) come back
    as FABRICATED items — the name the Unique ID, the dates a month's — and "Kickoff" is skipped (`_uid_header`: more
    than half of column C dated reads as a 2.1 list, `reports/onepager.py:960-973`); finish before start comes back
    swapped, a blank name skipped; an ordinary list, the control, comes back equal. And v1's proof population was
    empty: `guess_mapping` selects nothing on 29 of 29 fixtures (nor on any of the 43 tracked MSPDIs the reader reads —
    the 29 and 14 under `00_REFERENCE_INTAKE/`; v2 counted 42 (anchor moved, session 5) —
    though it does select on a hand-built file whose aliases say so); only 4 of the 29 carry a Flag field.
  - G23 (arch, law2, law1): session state → copies in both documents; a kind, not a sentence; comparator named.
  - G24 (law1, law2, arch): `derived` only in format 4; never the sheet parser; items compared; 8 MB at export.
  - G25 (law1, arch): all four carriers pinned; the oracle the 2.2.2 archive, not this tree; named `RECORD_2_2`.
  - G26 (law1, arch, law2): sixteen columns read thirteen wide → eleven per row, a sheet per slot, Unique ID checked.
  - G27 (arch, law2): shape and percent in item alt text, the shape loss named; law1's alt-text limit kept.
  - G28 (law2, arch): items keep stored dates, drawn at the finish; summary + milestone ruled; no start delta.
  - G30 (arch, law2): `uid_column` stays "B"; the words switch on `derived`; a sentence census.
  - G31 (law1, arch): UTF-16 / DOCTYPE / .xls sniffed; one upload; request thread; output polled; task, element caps.
  - G33 (law1, arch): `stop()` names what it left; the docstring made true; tests isolated from a `/quit`.
  - G34 (law2, law1, arch): switch rule; change of shown values; signs; plain floats; column pairs; row columns.
  - G35 (law1, law2, arch): `left_out` structured; exports carry counts and Unique IDs; title kept out; two units.
  - G36 (law1, arch): interned by digest, at most four schedules, re-uploads measured; the digest never exported.
  - G32 and G37 held (G32: the shared base is one sentence's head; G37: the part's `format="1"` is not the record's).
  - The attack's own claim that fell (law2; re-run): "the SSI goldens hold 204 values, none fractional, so the two
    decimals are not SSI-validated" counted three of the six goldens. The other three hold 795 fractional values, and
    LODESTAR's two decimals meet them: the hard-file 8 h / 24 h exports' 200 rows (73 at one decimal, 6 negative)
    within 0.01 d (worst 0.0050), the leveled file's 783 dependencies (722 at full precision) within 0.02 d (worst
    0.0058); a +0.05 d perturbation goes red. Assumption 11 records it.
  - MISSING (law2) → finish before start G29 · summary marked Milestone G28 · column F and `complete` G29, G34 · the
    switches in the record G23, G24 · swap on a restored pair G23 · the change's rounding and −0.00 G34 · Excel
    number-format plumbing G34 (dropped) · which product number G23, assumption 11 · `SlackTable.notes` G23 · a
    nameless target G23 · duration extras and "was" across day lengths G35 · the extras' format comparator G35 · a
    REMOVED row's slack G34 · G29's proof population G29 · a memory candidate: no contract item (its "whole days only"
    half fell, above).
  - MISSING (law1) → worker-thread tracebacks G31 · a .mpp's XML growing past 64 MB for 180 s G31 · "64 MB" for a .mpp
    G31 · field labels as JSON keys G24 · no task-count bound G31, G36 and UNVERIFIED · the GET routes and the target
    picker: OPEN — pre-existing (`/api/state` and `/export/*` carry no per-session secret, so any local account can
    read them), widened by D5's picker (every task name of the CURRENT schedule); stage C's, ruled by the lead before
    C builds the picker.
  - MISSING (arch) → the 2.3 collision list G24 · restoring the pair's state G23, G24 · `_is_export_workbook` G26 ·
    `MAX_PAYLOAD_BYTES` G24 · an old .xls G31 · positional extras G34 · the LibreOffice `_slide_of` witness G24 ·
    one-day tasks turned diamonds G27, G28, G29 · POLARIS²'s `SessionState` and the session doubles: obviated (G23
    adds no session attribute).
- **What fell on 2026-12-04** (session 5: the operator's rulings 6-11, maps M1 and M2, the planner's QC-3; "executed"
  marks a check run on the pristine tree, or on a sandbox copy of it, for this text):
  - To the rulings: G23's comparator (6 — the Path page now shows the same figure) · G28's Summary-and-Milestone
    default (7 — confirmed) · G34's "only while shown" (8 and 11 — all the slack data, always; G7 and G35 stand) ·
    G24's format-3 reservation and its collision list with the 2.3 unit (9 — shelved) · one pull request for dates and
    `.mpp` (10 — the dates shipped as 2.4.0; this unit is 2.5.0).
  - G25's one-key mutant (executed): `"derived": ""` in `_list_record` reddens the JSON alone; four mutants, one per
    carrier.
  - G29 (M1 F2, F3; hazards 2 and 14): "verbatim, untrimmed" (the reader strips); "10,763 task names"; "F blank" on
    the Excel carrier (G44); the placeholder twin as described (it needs every row) and a lone date-like name.
  - G31 (M2 G31-07, G31-12, G31-20; the first executed again): a UTF-16 file with no mark is READ and garbled, not
    refused (G46); "9.7 MB → 23.8 MB" was a mixed pair; three more actions replace a slot's document; the "five
    body-cap pins" are a constant, six tests and ten further uploads.
  - G33 (M2 G33-07, G33-12): the docstring is true of today's code; the red-first pair is green today (G47).
  - G34 (M1 F4): the shared Timeline tableset has no complete column. G36 (M2 G36-06): MPXJ's XML is NOT
    deterministic — settled. G37 (M1): the custom part's bytes ARE asserted with a payload.
  - D3, D4 and D6 as first written — extras as (label, value), "slack minutes", "refuse 3 by name", the unsigned
    change, the columns' order — each already overruled by G24 / G34 v2 or by a ruling: rewritten in place, below.
  - The planner's own, found after the lead's checkpoint (`60ef7fab`): the tree MOVED while the plan was written
    (`0c431923`: R10 in, the member-count test renamed) — the anchors of sub-stages B8-B11 were read again there; an
    identity pin the plan said moves must HOLD (POLARIS²'s chrome keeps `COMPARE_EXPLAINER`, the very object); G31's
    gate left the body read outside it (G46 g). The plan's QC-3 table, rows 23-27, holds the detail.
  - What HELD (executed, session 5): assumption 5 — a document that carries its schedule keeps swap, undo / redo,
    snapshot, the preview copy and both caches working, where three naive designs fail; D3's fields at their defaults
    leave an Excel list's eight record carriers and six exports byte-equal and 245 existing tests green; the released
    2.2.1, 2.2.2 and 2.4.0 archives run under Python 3.10 and write this tree's carriers; G29's population (29 files,
    2,150 items, none empty) and G28's counts; every pin the stage-B plan names exists under that name.
- **What fell in the plan's attack** (SK1 and SK2 on the stage-B plan, 2026-12-04, ruled by the reviser RV: 21
  findings, 21 accepted, each re-run or re-read first; detail in `<scratchpad>/plan/REVISION.md`, the plan's QC-3
  rows 28-48):
  - SK1-01 G27: the alt text's `shape` and `percent` cannot come from the layout (no field; a field reddens 2.4.0's
    census) — the export actions hand them over. SK1-02 G23, G24: "notes (page only)" broke the round trip — the
    notes are (kind, count) pairs, carried. SK1-03 G27: the Title marker is `_record`'s to write, not the painter's.
    SK1-04: G35's carrier grep was missing from later sub-stages' gates. SK1-05 G27: "without a word" — the released
    readers print a generic sentence, and turn shapes both ways. SK1-06 G28: three product views place a milestone
    at its start, two at its finish. SK1-07 G35: the duration extras are a named Law-2 exception.
  - SK2-01 G23, G38, D6 → G49: an undrawn target's name left the machine. SK2-02 G35 → G50: "left off … rightly"
    crossed ruling 8's terms. SK2-03 G47: a Ctrl+C left a copy on disk unnamed. SK2-04 G45(b): "pinned as found"
    pinned nothing; "2.9" restores; and "inf" reaches a 500 (the reviser's own). SK2-05 G35: the metadata list was
    five of nine. SK2-06 G36: the digest's "never exported" had no test. SK2-07 G39: a mixed pair could not clear its
    target. SK2-08 G31, G46(e): any OLE2 file went to disk and a JVM. SK2-09 G31, G46(g): the gate before every body
    regressed an .xlsx beside a conversion. SK2-10: the UTF-16 defect had no owner — stage F's list. SK2-11: who
    rules each reading. SK2-12: STAGE-RULES still says "LODESTAR 2.4" (the lead's). SK2-13 G47: the watch's thread
    model. SK2-14 G46(g): bodies within today's cap are unbounded in number (B10 measures).

## Design

### D1 — dates at the bar (`reports/onepager.py`, `reports/onepager_compare.py`, five painters, the oracle)

SHIPPED as LODESTAR 2.4.0 (#744, `main` @ `bb33bd23`) and no longer this unit's to build: what follows is the record
of the design, in which "`main`" is the 2.2 program the dates were measured against (amended 2026-12-04, ruling 10).

- An activity draws THREE runs: its start date (`mdy(start)`), its finish date (`mdy(finish)`) and its name.
  Start, first place that holds: LEFT of the bar, end-anchored `DATE_GAP` (5.0 pt) from the bar's start edge,
  inside the chart (`>= x0 - 1`) and — on Compare — clear of the row's ghost and connector by the rules
  `place_label` already applies to a label (`own` / `gap` / `shaft`); else INSIDE the bar at its left end
  (start-anchored `bar_x0 + 2`). Finish mirrors it: RIGHT of the bar (`<= x1 + 1`), else INSIDE at the right
  end (end-anchored `bar_x1 - 2`). Inside capacity is sized in the widest inside face, 2-pt pads, 4 pt between
  two inside runs.
- The name run is `Name` alone, placed by 2.2's own order with the bar PLUS its outside dates as the shape:
  inside-first (2.2's condition, in the room the inside dates leave), right (after the finish), left (before
  the start), inside, rows of its own under the bar. The check stays with the name (ADR-0526).
- G2's fallback: the whole item as 2.2 drew it. Packing: an item's extent is everything it draws; first-fit
  unchanged. The data-date line breaks at a date run as at any label; link shafts pass under them.
- `Placed` (and Compare's item) gain, after their last field, with defaults that draw nothing:
  `start_label`, `start_x`, `start_anchor`, `start_inside`, `finish_label`, `finish_x`, `finish_anchor`,
  `finish_inside`. The names of every field the DATES added to a layout stand in one tuple,
  `reports.onepager.ADDED_2_4` (`ADDED_2_4_ITEMS`, ten run fields, with `ADDED_2_4_SLIDE`), so a digest can strip
  them; it is a released name now, and a layout field THIS unit adds goes in a tuple of its own, `ADDED_2_5` (G43)
  (amended 2026-12-04, ruling 10).
- THE SWITCH: `reports.onepager.DATE_RUNS = True`. With `False`, every layout equals `main`'s key for key once
  the `ADDED_2_4` keys are removed — proven on the whole seeded population against a pristine checkout.
- The oracle (`tests/reports/page_space_oracle.py`) models the two runs as roles of their item — on the page,
  on no other item's ink, an outside run beside its OWN shape, an inside run within its own bar, never across
  the ghost — each rule red first with a hand-built twin; the painters' role maps are extended, never bypassed.
- MEASURE FIRST (QC-3): before any painter is touched, the layout stage reports on the seeded population,
  2.2 against the new rule: rows per slide, label size, rows left off, items that took G2's fallback, bars
  whose dates went inside. If capacity falls materially the lead rules before the stage goes on.

### D2 — the schedule core (stage A; std-lib, Python 3.10)

`reports/schedule_read.py` (`read_mspdi`, `Schedule`, `SchedTask`, `SchedLink`, `SchedCalendar`, `FieldDef`,
`FieldMapping`, `Selection`, `select`, `guess_mapping`, `text_fields`, `flag_fields`, `value`, `display`,
`ScheduleError`, `MAX_SCHEDULE_BYTES`), `reports/schedule_slack.py` (`driving_slack`, `SlackTable`,
`SlackUnavailable`, `format_days`, `delta_days`), `lodestar/mpp_bridge.py` (`capability`, `convert`,
`BridgeError`). Oracles: the product importer field for field, the engine minute for minute, the committed
SSI goldens. Refused by name, never computed: a trace task with no stored dates, a percent or elapsed lag in
the trace, a summary / inactive / unknown target, a cycle; a DTD or entity declaration in any encoding.

### D3 — the document carries its schedule (`reports/onepager.py`, `web/lodestar_schedule.py` NEW)

- `OnePagerItem` gains `percent: float | None = None` (`None`: the list says nothing — every Excel list),
  `shape: str = ""` (`""` by its dates as today, `"task"`, `"milestone"`), `extras: tuple[tuple[str, str], ...]
  = ()` — (field KEY, shown value), the labels standing once per document in `extra_fields`: G34 v2 overruled
  this line's first "(field label, shown value)" (anchor moved, session 5). `milestone` becomes `shape == "milestone"
  or (not shape and start ==
  finish)`. `OnePagerDoc` gains `schedule`, `mapping` and `slack` (all `None` for an Excel list): swap, clear,
  undo, snapshot, preview and both cache keys then need no new place — the document is replaced whole. The whole
  list of fields, with G23–G36's, stands at the head of "Stage B's rulings". Executed in a sandbox copy (session 5):
  with every one of them at its default an Excel list's eight record carriers and six exports are byte-equal, and
  assumption 5 holds.
- A schedule document is DERIVED: `select(schedule, mapping)` gives the tasks; its `rows` are the template's
  six columns written from them (so every table and the record keep their row model), each item's `row` its
  row in that sheet; a flagged task with no swimlane value, no stored dates, or inactive is left out BY NAME (and,
  by G29, one with no name or a finish before its start; "by name" is the PAGE's — an export carries counts and
  Unique IDs: G35). Nothing is drawn until both the swimlane field and the include flag are chosen — the state EVERY
  real upload starts in (`guess_mapping` selects nothing on 43 of 43 tracked files): a schedule document of no items,
  a state today's code already meets for a header-only Excel list (executed, session 5: the slot holds the empty
  document; the PowerPoint and PDF actions answer a sentence, not a file; the workbook is written) — what its
  sentences SAY for a schedule ("No usable rows in … the sheet has no task or milestone rows" would be false) is
  sub-stage B2's and G30's.

### D4 — the record, format 4 (`reports/session_payload.py`, `web/onepager_actions.py`)

Written exactly when a list carries schedule-derived data; an Excel list's record stays byte-equal to 2.2's
(the format-1 and format-2 pins hold; B0's `RECORD_2_2` holds all four carriers). It adds, per list: the per-row
percent, shape, extras and slack AS SHOWN — working days to two decimals, never minutes (G34, G40); the selected
fields' keys and labels; the KEYS of the fields used as swimlane and include flag; the left-out tasks by Unique ID
and kind (G35); and the pair's slack state — the target's Unique ID and both switches always, the target's name
and each side's minutes per day and refusal kind whenever a target is set, whether or not "show driving slack" is
on (G38) (amended 2026-12-04, rulings 8 and 11). Never the key `tasks`, never an unselected field, never a
link of the schedule. Readers take 1, 2 and 4 and refuse every other number, 3 included, by today's sentence:
nothing reserves format 3 (amended 2026-12-04, ruling 9). The released 2.2.1, 2.2.2 and 2.4.0 archives are RUN
against a 2.5 export of each kind and what each does is written in the README (amended 2026-12-04, ruling 10).

### D5 — the studio (`web/lodestar_studio.py`, `web/lodestar_actions.py`, `lodestar/server.py`, the statics)

- A list slot takes `.xlsx`, `.mpp` and `.xml`; the kind is decided by the BYTES (a zip, an OLE2 compound
  file, an XML `<Project>`), never by the name. A schedule upload may be 64 MB.
- A schedule's card shows: the swimlane field (Text1–Text30, alias first), the include flag (Flag1–Flag20),
  "add a field" (standard fields the file carries, then its custom fields) with the chosen fields as removable
  chips, and one line of counts (tasks flagged, drawn, left out by name). Compare gets one mapping PER slot;
  a newly loaded second schedule starts from the other slot's mapping where the same fields exist.
- Compare with two schedules: a DRIVING SLACK section — the target (a typed Unique ID with a list of the
  CURRENT schedule's tasks to pick from; it need not be on the slide, though its name then never leaves: G49),
  "show driving slack" and "show the change from PRIOR". With an Excel list on either slot the section's controls
  are HIDDEN and ONE plain line stands in their place, saying what loading a .mpp would add — the operator's ruling
  15, which replaces the DISABLED state this bullet first planned (amended 2026-12-04, session 7) — save the
  clearing of a target a schedule document still holds, which stays offered
  (G39; amended 2026-12-04, attacks SK2-01 and SK2-07) — and
  matching falls back to today's rules (Unique ID when the Excel list has the column, else swimlane and name
  with the standing notice). Swap keeps the target and re-checks it. The same rule holds for EVERY option a loaded
  file cannot support (the schedule card's fields on an Excel list, the delta basis of ruling 16, the slack
  switches): hidden, with one plain line — never greyed out; the actions keep refusing by name as the backstop
  (sub-stage B9), so a hand-made request is still answered truthfully.
- The delta basis (the operator's ruling 16; NOT built before stage C — its plan is attacked first): the analyst
  picks one DATE field of the same schedule (Baseline Finish, for example); LODESTAR shows Finish minus that date
  in WORKING days of the file's project calendar, as MS Project's own Finish Variance, in the tables and in every
  export. An Excel list has no such field: the picker is hidden there, with its one line (ruling 15).
- Every control is a working form without scripting; every action is undoable and named in the session log.

### D6 — progress, extras and slack on the slide (layout + five painters + legend + tokens)

- Progress: `Placed.progress` (the percent) and `progress_x` (where the completed span ends); the completed
  span is the bar's own hue mixed 35 % toward the theme's ink (a token per hue and view; a table for print),
  clipped to the bar's shape; a legend entry "Shaded: % complete" when any item carries a percent.
- Extras: after the name, ` · <label> <value>` for each selected field that has a value.
- Slack (Compare, a target set, both lists schedules): a run after the name — `DS 12.00 d` and, with the
  change shown, `(was 15.00 d, −3.00 d)`: the change ALWAYS signed, `+` or `−` (U+2212, never the ASCII hyphen this
  line first showed), and `+0.00 d` when there is none (G34) (anchor moved, session 5) — in a neutral ink, never the
  date-status colours; the target itself reads `DS 0.00 d (target)`; a legend entry names the target — by its name only while it is
  drawn, else "Unique ID N" (G49; amended 2026-12-04, attack SK2-01). The run and
  the legend entry are drawn only while "show driving slack" is on; the DATA leaves and fills the tables whenever a
  target is set (G38). Tables: three columns in G34's order and words — prior, current, change, each "(working
  days)" (amended 2026-12-04, rulings 8 and 11). A change of slack alone is NOT a change-log entry.
- Layout fields: `progress`, `progress_x` and whatever the runs of the extras and of the slack need are THIS unit's,
  so they stand in `ADDED_2_5`, never in the released `ADDED_2_4` (G43).

### D7 — Law 1

The bridge is LODESTAR's first write of operator data to disk: a private temporary directory, removed on
every path, registered in the transport census; no network; error messages carry no content. The README's
"live only in memory" sentences are reworded to the truth.

## Stage plan

| stage | where | does | proof it leaves (red first) |
|---|---|---|---|
| A | main tree | D2 + archive registration + attack + fixes | differential vs importer and engine on every tracked MSPDI fixture; SSI goldens through the new reader; hand-built blind-spot cases; mutants killed by name; executed under Python 3.10 |
| D1 | — | SHIPPED as LODESTAR 2.4.0 (#744, `main` @ `bb33bd23`): measure, layout, oracle, five painters, contrast tokens, pins (amended 2026-12-04, ruling 10) | #744's own record — which the operator merged as an unfinished snapshot: unaudited, and not this unit's to hold up for |
| D1b | — | SHIPPED with D1 as LODESTAR 2.4.0 (#744): the five painters, contrast ink (G9) (amended 2026-12-04, ruling 10) | as D1 |
| merge | lead, DONE | the other way round: `main` @ `bb33bd23`, with the dates, merged INTO this branch (`e2a21b07`), the archive rebuilt, never a side picked (amended 2026-12-04, ruling 10) | the branch's archive is current and reports 2.4.0 until stage F |
| R10 | worktree, then the lead — DONE (`0c431923`) | this unit's first step: the bridge's R10 fix, red first, and "LODESTAR 2.4" renamed 2.5 in the bridge's comments and in the member-count test's name — applied and the archive rebuilt by the lead BEFORE stage B | a relative pin with the working folder gone is refused by name |
| B | main tree — THIS unit | D3, D4, the actions, the server's sniff and caps, the tables' columns, in twelve sub-stages one after another (B0 … B11: `<scratchpad>/plan/STAGE-B-PLAN.md`) (amended 2026-12-04, ruling 10) | derive → export → restore round trips; the released 2.2.1, 2.2.2 and 2.4.0 archives run on 2.5 exports; an Excel list's record byte-equal to 2.2's and its six exports byte-equal to 2.4.0's |
| C | main tree, after B — this unit | D5 | every control by form and by script; undo; disabled states; rendered in the four views |
| D2 | main tree — this unit | D6 | oracle rules for the new marks; contrast computed for every hue, view and tone; five painters agree |
| E | — this unit | whole-unit attack: parity, Law 1, the rendered studio, exports through LibreOffice / poppler / the released archives (2.2.x and 2.4.0) | every finding with a reproducer; fixes red first |
| F | lead — this unit | close-out, in the order of the list below: versions, archive, gate in chunks, README / USER-GUIDE / DESIGN-SYSTEM, the ADR, the state documents (with #737's merge and runs 2062 / 2064), wheel + nine installers LAST, push, draft PR (amended 2026-12-04, ruling 10) | the gate's counts; the drift guards |

### What stage F owes at close-out (amended 2026-12-04, ruling 10)

1. **The version, 2.5.0.** `web/lodestar_shell.py::VERSION` is `"2.4.0"` on this branch — the merge brought it —
   and becomes `"2.5.0"`; the pins that name the program's version move by name
   (`tests/lodestar/test_lodestar_surface_uid.py::test_the_program_is_2_4_0_and_its_readme_says_what_2_1_does_with_its_exports`
   first; the member-count test's name in `tests/lodestar/test_lodestar_pyz.py` says "lodestar_2_5" since
   `0c431923` and moves only with the count). The PRODUCT's version and the ADR's number are the next free ones on
   that day — fetch, and list the open pull requests, before taking either.
2. **ADR-0554's sentence, in LODESTAR's README.**
   `docs/adr/0554-the-path-page-shows-driving-slack-to-two-decimals-as-ssi-does.md`,
   section "Consequences", its last bullet (lines 155-158, headed "For #738's LODESTAR 2.4 README" — the unit is
   2.5.0 now), names the sentence the README should carry, verbatim:
   > Driving slack is shown in working days to two decimals, rounded half away from zero, and never as −0.00 — the
   > same figure as POLARIS²'s Path Analysis grid (ADR-0554). Against SSI's own trace log (3,181 rows in eleven
   > committed reference runs) it agrees on 3,163; at 11 exact half-hundredths SSI rounds the other way (−6.125 d:
   > −6.12 in SSI, −6.13 here), and 7 rows differ in the minutes themselves.

   Its figures are ADR-0554's, testimony until re-run; "never as −0.00" is G40's to make true of LODESTAR.
3. **The README's other owed sentences**: what the released 2.2.x and 2.4.0 do with a 2.5 export of each kind (G24,
   G27 — from sub-stage B5's runs); that a `.mpp` is refused when its XML passes 64 MB (G31); the private folder and
   a stopped LODESTAR (G6, G17, G33), and that a console closed outright cannot name a folder left on disk, which the
   next start's sweep removes (G47); the readings G38–G50 the operator has not reversed, G49's and G50's defaults
   among them (amended 2026-12-04, attacks SK2-01, SK2-02, SK2-03). The USER-GUIDE and DESIGN-SYSTEM follow. 2.4.0 is
   a RELEASED reader now: the README's format sentences name it.
3a. **The product's UTF-16 defect** (G46 a), reported to the operator in the ADR and the pull request: POLARIS²'s
   importer reads a UTF-16 file with no mark and garbles its non-ASCII text ("Café" comes back as other characters:
   re-run by the reviser with the attack's `probe_s19.py`). The lead may send it before stage F (amended 2026-12-04,
   attack SK2-10: the report had no owner).
4. **The archive** rebuilt (`python tools/lodestar/build_lodestar.py`) and checked on Python 3.10; the gate in chunks.
5. **The ADR** (the next free number) folds this file in — every flag, what fell on each attack, every UNVERIFIED —
   and the state documents move with it (`tests/test_state_docs.py`).
6. **The wheel and the nine installers LAST**, after every byte they embed is final: the installers' embedded-wheel
   lockstep is red on #738 until then, as expected, and no CI re-run is spent without the operator.

## Assumptions to attack (QC-3) — status

| # | assumption | status |
|---|---|---|
| 1 | a std-lib replica matches the engine's driving slack | reader's prototype: 0 mismatches in 116,443 values on 29 fixtures; stage A re-proves it in the tree |
| 2 | MPXJ's MSPDI carries Text / Flag definitions with aliases | executed: 83 definitions in the Large Test File, flags written only when true |
| 3 | the archive runs on Python 3.10 | executed: 2.2.1 `--version` and imports under CPython 3.10.20 (installed with uv) |
| 4 | a conversion is quick and bounded | executed by a reader: 1.3–3.4 s, runs under `-Xmx128m`; 9.7 MB `.mpp` gives 23 MB XML |
| 5 | a document that carries its schedule keeps swap / undo / cache working | executed in a sandbox copy of `src/` (session 5, the planner's probe `<scratchpad>/plan/p/probes/q2_assumption5.py`, on the Large Test File pair): HOLDS for D3's design — swap, undo and redo by reference, `snapshot()`, the preview copy, both cache keys, an equal re-derivation — and FAILS for three naive ones (a session attribute: POLARIS²'s `snapshot()` raises AttributeError; a COMPARED schedule field: 13.8 ms an equality against 0.05 ms; no interning: 60 re-uploads keep 60 schedules). Sub-stage B0 repeats it as its failing-first experiment; B1 and B2 build it in the tree (anchor moved, session 5) |
| 6 | three runs per bar do not cost the slide its capacity | D1's — shipped with 2.4.0 (#744); not re-verified by this unit (anchor moved, session 5) |
| 7 | switch OFF equals `main` key for key | D1's — shipped with 2.4.0 (#744) and pinned there (`tests/reports/test_onepager_date_runs.py`); not re-verified by this unit (anchor moved, session 5) |
| 8 | the released readers — 2.2.1, 2.2.2 and 2.4.0 — refuse a real format-4 export by name | UNTESTED on real exports — sub-stage B5 (the attack ran synthetic format-4 JSON and .xlsx on 2.2.x only) (amended 2026-12-04, ruling 10). A deck whose record is gone is NOT refused: 2.2.1 and 2.4.0 rebuild it from the shapes with a generic sentence, shapes turned (synthetic, attack SK1-05, re-run; G27) |
| 9 | a 23 MB MSPDI parses within the server's time and memory | executed (map M2, A-03): the 22.97 and 23.76 MB XML read in 0.76–0.94 s, 2,126 tasks, memory 54 → 239–245 MB; the upload's multipart parse 0.6 s, +242 MB. The real route at the 64 MB cap is still owed (sub-stage B8) (anchor moved, session 5) |
| 10 | CI has Java 17+ for the one real-conversion test and the parity gate's skip accounting is untouched | UNVERIFIED until the first CI run |
| 11 | driving-slack comparator: LODESTAR = the engine, 2 dp, held to SSI; the product's Path page shows the same two decimals since #743 (ADR-0554) | executed: G23; map M2, section 5 (amended 2026-12-04, ruling 6) |

## UNVERIFIED (carried into the ADR unless a stage settles it)

- Microsoft Project's own "Save As XML": every MSPDI in the corpus was written by MPXJ, none by MS Project.
- Windows and macOS: Java discovery, the no-console flag, temporary-directory removal — executed on Linux only.
- Real PowerPoint and Acrobat on an export of this unit; real Calibri (amended 2026-12-04, ruling 10).
- Whether SSI floors a negative sub-day slack as the engine does (ADR-0306's standing ask). ADR-0554 records what
  SSI's own trace log shows of the DISPLAY: 3,163 of 3,181 rows agree with two decimals half away from zero, 11 exact
  half-hundredths round the other way, 7 differ in the minutes themselves — its figures, not re-run here
  (anchor moved, session 5).
- Memory, which stage B owes (G31, G36): peak RSS through the real route at the 64 MB cap, one schedule upload at a
  time (sub-stage B8), and 60 alternating re-uploads of the largest MSPDI (23,757,515 bytes) in both slots under
  G36's interning and its four-schedule bound (B10). Known so far, MEASURED at size by map M2 (session 4; v2's
  figures were extrapolated from 2–16 MB): the server's own multipart parse costs 9.6–11.0× the body, +616 to
  +642 MB at 64 MiB; the real 22.97 MB MSPDI reads at 54 → 239–245 MB; a crafted `<Project>` of tiny elements costs
  24.0× at 16 MiB and 22.1× at 64 MiB, and 64 MiB of `<a/>` under `<Project>` is READ as no tasks at +1,415 MB in
  10.5 s (anchor moved, session 5). With the route's number in hand
  the lead rules whether an upload's file part is taken by slicing the body (the email parser then reading the part
  headers only).
- The task and element caps' values, which stage B owes (G31; sub-stage B10): 400,000 minimal tasks (17,489,054
  bytes) read in 5.8 s at a 503 MB high-water mark (map M2, A-07, its own minimal shape; v2 had 16.7 MB, 7.3 s,
  343 MB) (anchor moved, session 5); `select`, the layout, `driving_slack` and the target picker at about
  10^6 tasks were not run, and each holds the session lock that Quit waits behind. Until they are measured, the caps
  have no number.
- Memory with FOUR distinct schedules alive at the caps (G36's bound at its limit), and with N bodies within today's
  20 MiB cap held at once on the restore route and as .xlsx lists — unbounded in number, as in 2.4.0 (G46 g; attack
  SK2-14): sub-stage B10 measures both; the lead rules whether to bound the second (amended 2026-12-04).
- The output watch's `communicate()` timeout loop and the folders named at exit on Windows and macOS (G47; attacks
  SK2-03, SK2-13): executed on Linux only.
- MPXJ beyond the two ProgID alterations tried (G46 e: `MPP15` and Word's refused, the original read); real .doc,
  .ppt and .msg files (attack SK2-08).
- Where the product's five views place a milestone ON SCREEN (G28: read from the source, nothing rendered; attack
  SK1-06).

## Order as re-planned (2026-12-04, session 5: after rulings 6-11 and #744's merge)

The order of 2026-12-02 (A's fixes ∥ D1b → A's re-verify ∥ D1's attack → merge → B → C → D2 → E → F) is history:
the operator split the dates out, and they shipped as LODESTAR 2.4.0 (#744) (amended 2026-12-04, ruling 10). What is
on this branch: stage A, the schedule core (built, attacked, fixed), and `main` @ `bb33bd23` merged in (`e2a21b07`),
dates and all. What is next, one after another in the main tree: the bridge's R10 fix (DONE: applied and the
archive rebuilt by the lead, `0c431923`) → B0 → B1 → B2 → B3 → B4 → B5 → B6 → B7 → B8 → B9 → B10 → B11 → C → D2 →
E → F. B0 changes no source: it pins what stage B must not move, and stage B does not go past it until its pins are
in and its experiment has answered. A sub-stage that adds an archive member or a static file registers it and says so in
its return; the LEAD rebuilds the archive. The model: the operator last said the strongest available one for the
lead and every agent (ADR-0240). The stage-A attack's findings, reproducers and held list: `<scratchpad>/build/V.md`
and `<scratchpad>/build/V/` (copied into the branch under `docs/STATE/lodestar-2.4-build/wip/notes/`).
