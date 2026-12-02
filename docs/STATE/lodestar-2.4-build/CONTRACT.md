# LODESTAR 2.4 — the lead's build contract (WORKING FILE: folded into the ADR and deleted at close-out)

Base: `main` @ `78685917` (#737; ADR-0546, v1.0.301, LODESTAR 2.2.1). Branch `claude/nice-fermi-vwsjau`.
Target: LODESTAR **2.4.0**, v1.0.302, record **format 4**, the next free ADR number at close-out (fetch and
list the open pull requests first). "2.3", "format 3" and `docs/STATE/lodestar-2.3-build/` belong to another
session's unmerged unit (`origin/claude/lodestar-app-updates-q4xos3`: pagination, a 7-pt floor, 11 x 17) and
are NOT used here. A stage reads this file FIRST; where it and the code disagree, the stage reports it.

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
  its dates are equal; a flagged SUMMARY task is drawn as a bar over its own dates.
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
  found converter or Java in a folder another user can write is refused by name. (Wording corrected by session 3, from the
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

- **Stage B's rulings G23–G37** (lead, 2026-12-02, session 3, from five read-only maps of the subsystems stage B touches;
  each is one place and the operator's to reverse; each was ATTACKED before stage B built on it — see NEXT-SESSION.md).
- **G23** (the pair's slack state) the driving-slack TARGET and the two switches ("show driving slack", "show the change
  from PRIOR") belong to the Compare PAIR, so they live on the SESSION (LODESTAR's Compare state: undo CONTENT, the
  snapshot protocol, the Compare cache key), never on a document — D3's "swap needs no new place" is false for them.
  Each document carries only the VALUES of its drawn rows: `OnePagerItem.slack_minutes: int | None = None` and
  `OnePagerDoc.slack: SlackInfo | None` (target Unique ID, target name, the file's minutes per day, and `refusal`: ""
  or G13's named sentence for that side). Re-derived when the target or either schedule changes; swap keeps the
  target and re-derives both sides (the re-check: a target the new CURRENT file lacks is refused by name, nothing
  drawn). The SlackTable itself (every trace task, undrawn ones too) is never kept on a document (G10).
- **G24** (the record's number) `session_payload.FORMAT` keeps meaning the Unique-ID format (2). A new constant, 4, is
  written exactly when a list in the export is schedule-derived — `OnePagerDoc.derived: str` ("" an Excel list,
  "schedule" a schedule), carried IN the record, so export → restore → export writes 4 again with the same values.
  Readers take 1, 2 and 4 ("formats 1, 2 and 4"); any other number is refused by today's sentence. 3 stays reserved
  for the 2.3 unit's page sizes: whichever unit merges second defines the combined case (recorded, not built here).
  Both operator archives run against 2.4 exports: 2.2.1 AND 2.2.2 (from git history, a scratch probe); the README says
  "LODESTAR 2.2.x".
- **G25** (pin before change) before any record code changes, a format-2 record (a Unique-ID Excel list exported by
  this tree) is pinned BYTE FOR BYTE, red first under a one-key mutant — only format 1 has a byte pin today.
- **G26** (the Excel carrier) format 4's per-row values go in a NEW sheet, "Schedule (restore)" (row, percent, shape,
  slack minutes, then at most six label / value pairs: 16 columns at most); "List (restore)" and `RESTORE_COLUMNS = 13`
  are untouched, and the new sheet is read only for format 4.
- **G27** (a deck that lost its record) a schedule-fed deck restored through the alt-text fallback restores its bars as
  2.2 does and NAMES what it could not carry ("% complete, the extra fields and driving slack were in the record this
  deck has lost"). 2.2.x restores such a deck's bars without a word: the README says so.
- **G28** (a milestone's date, G4) a task the file marks Milestone is derived with start := finish (drawn and labelled
  at its finish); the file's own start appears only as an extra field the operator selects.
- **G29** (the derived rows) a schedule document is built DIRECTLY from `select()`; its `rows` are written so that the
  sheet parser reads back the SAME items (ADR-0544) — dates written ISO `yyyy-mm-dd`, the Unique ID column always
  present — and that is PROVEN on the population (every tracked MSPDI, the guessed mapping and a flag mapping) by a
  test. A flagged task with no name is left out by name ("Unique ID 12 has no name"), never given a made-up one.
- **G30** (no false sentence about a schedule) a schedule document's sentences never cite spreadsheet columns: its
  `uid_column` / `status_column` are "" and every sentence that names a column says, for a schedule, "the schedule's
  Unique IDs" / "100 % complete".
- **G31** (intake, LODESTAR's alone — G11) the sniff and the dispatch live in LODESTAR-only code (`lodestar/server.py`
  or a module only it imports); POLARIS²'s intake and the shared readers keep their Excel-only behaviour. Kinds by
  the first bytes: `PK\x03\x04` → today's .xlsx path; the OLE2 magic → the bridge, then `read_mspdi`; text whose first
  element (after an optional UTF-8 mark, white space, an XML declaration, comments and processing instructions) is
  named `Project` → `read_mspdi`, which reads or refuses it by its own rules; anything else → today's sentence. Body
  caps are fixed per route before a byte is read: the list routes 64 MB plus framing, risks and restore 20 MB plus
  framing; an .xlsx over 20 MB is refused after the read by today's sentence; a 413 names its route's cap. The
  conversion and the parse run OUTSIDE the session lock; conversions are serialised by a lock in the bridge (one JVM
  at a time).
- **G32** (LODESTAR's own words) LODESTAR's empty state and help invite `.mpp` / `.xml`; POLARIS²'s stay Excel-only and
  keep their pins: the "ONE copy" sentences become a shared base plus LODESTAR's addition.
- **G33** (the stopped page) "Everything it held was in memory and is gone" is made true by ORDER: the stopped page is
  sent only after `mpp_bridge.stop()` has run (no conversion alive, its folder removed).
- **G34** (the tables) drawers show an em dash for a missing value; Excel writes an EMPTY cell; driving slack is a NUMBER
  of working days (2 decimals, half-up, G18; Excel number format `0.00`), never "—" text in a numeric column. Columns
  follow the existing Compare tables' order and say their unit: "Prior driving slack (working days)", "Current driving
  slack (working days)", "Driving slack change (working days)" (current − prior; signed as the surface prints its
  other deltas). Extras: one column per selected field, headers from the document's MAPPING in selection order (stable
  for an empty or windowed document), at most six; on Compare the CURRENT slot's fields, the prior's value where the
  prior's mapping selects the same field ID, else missing. The standard fields every table already shows (Unique ID,
  Name, Start, Finish) are not offered as extras. No table column states something false about a schedule.
- **G35** (stage A's API at the edges) the studio offers Text1–Text30 for the swimlane and Flag1–Flag20 for the flag;
  `select()` stays general. G7's six-field cap is enforced where the mapping is built (a seventh field is refused by
  name). A schedule item's `percent` is the task's stored % complete (0 when the file stores none, MS Project's own
  0 %); `None` still means "an Excel list". The slack CHANGE between files whose project calendars count a day
  differently is not computed: missing, and the note names both day lengths (Law 2: two units). Left-out tasks: the
  PAGE names each (Unique ID, name, reason); EXPORTS carry counts and Unique IDs only (G7's safe reading). The
  schedule's own title never prefills the slide's. A second slot's mapping is reused by FIELD ID (MS Project's fixed
  constants) — UNVERIFIED for MS Project's own XML (the corpus is MPXJ-written).
- **G36** (memory and caches) undo captures share one Schedule object by reference while it is unchanged; stage B
  MEASURES peak memory with the largest conversion (the 23 MB MSPDI) in both slots plus 60 undo steps of mapping
  changes, and if that is too large the oldest captures keep their documents and drop the schedule ("needs the file
  again", as after a restore). `cached_layout` stores the key on a hit; `OnePagerDoc.schedule` is compared by a digest
  of the bytes read (`schedule_digest`), never by deep equality.
- **G37** (bytes nobody pins) any change to the PDF's attachment description or the custom XML part's constants needs a
  byte pin WITH a payload first: the switch-OFF pins carry none.

## Design

### D1 — dates at the bar (`reports/onepager.py`, `reports/onepager_compare.py`, five painters, the oracle)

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
  `finish_inside`. The names of EVERY field this unit adds to a layout stand in one tuple,
  `reports.onepager.ADDED_2_4`, so a digest can strip them.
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
  = ()` (field label, shown value). `milestone` becomes `shape == "milestone" or (not shape and start ==
  finish)`. `OnePagerDoc` gains `schedule`, `mapping` and `slack` (all `None` for an Excel list): swap, clear,
  undo, snapshot, preview and both cache keys then need no new place — the document is replaced whole.
- A schedule document is DERIVED: `select(schedule, mapping)` gives the tasks; its `rows` are the template's
  six columns written from them (so every table and the record keep their row model), each item's `row` its
  row in that sheet; a flagged task with no swimlane value, no stored dates, or inactive is left out BY NAME.
  Nothing is drawn until both the swimlane field and the include flag are chosen.

### D4 — the record, format 4 (`reports/session_payload.py`, `web/onepager_actions.py`)

Written exactly when a list carries schedule-derived data; an Excel list's record stays byte-equal to 2.2's
(the format-1 and format-2 pins hold). It adds, per list: the per-row percent, shape, extras and slack
minutes, the selected fields' labels, the names of the fields used as swimlane and include flag, and the
slack's target (Unique ID, name, minutes per day). Never the key `tasks`, never an unselected field, never a
link of the schedule. Readers take 1, 2 and 4 and refuse 3 by name; the 2.2.1 archive is RUN against a 2.4
export of each kind and what it does is written in the README.

### D5 — the studio (`web/lodestar_studio.py`, `web/lodestar_actions.py`, `lodestar/server.py`, the statics)

- A list slot takes `.xlsx`, `.mpp` and `.xml`; the kind is decided by the BYTES (a zip, an OLE2 compound
  file, an XML `<Project>`), never by the name. A schedule upload may be 64 MB.
- A schedule's card shows: the swimlane field (Text1–Text30, alias first), the include flag (Flag1–Flag20),
  "add a field" (standard fields the file carries, then its custom fields) with the chosen fields as removable
  chips, and one line of counts (tasks flagged, drawn, left out by name). Compare gets one mapping PER slot;
  a newly loaded second schedule starts from the other slot's mapping where the same fields exist.
- Compare with two schedules: a DRIVING SLACK section — the target (a typed Unique ID with a list of the
  CURRENT schedule's tasks to pick from; it need not be on the slide), "show driving slack" and "show the
  change from PRIOR". With an Excel list on either slot the section is shown DISABLED with the reason, and
  matching falls back to today's rules (Unique ID when the Excel list has the column, else swimlane and name
  with the standing notice). Swap keeps the target and re-checks it.
- Every control is a working form without scripting; every action is undoable and named in the session log.

### D6 — progress, extras and slack on the slide (layout + five painters + legend + tokens)

- Progress: `Placed.progress` (the percent) and `progress_x` (where the completed span ends); the completed
  span is the bar's own hue mixed 35 % toward the theme's ink (a token per hue and view; a table for print),
  clipped to the bar's shape; a legend entry "Shaded: % complete" when any item carries a percent.
- Extras: after the name, ` · <label> <value>` for each selected field that has a value.
- Slack (Compare, a target set, both lists schedules): a run after the name — `DS 12.00 d` and, with the
  change shown, `(was 15.00 d, -3.00 d)` — in a neutral ink, never the date-status colours; the target itself
  reads `DS 0.00 d (target)`; a legend entry names the target. Tables: three columns (current, prior, change).
  A change of slack alone is NOT a change-log entry.

### D7 — Law 1

The bridge is LODESTAR's first write of operator data to disk: a private temporary directory, removed on
every path, registered in the transport census; no network; error messages carry no content. The README's
"live only in memory" sentences are reworded to the truth.

## Stage plan

| stage | where | does | proof it leaves (red first) |
|---|---|---|---|
| A | main tree | D2 + archive registration + attack + fixes | differential vs importer and engine on every tracked MSPDI fixture; SSI goldens through the new reader; hand-built blind-spot cases; mutants killed by name; executed under Python 3.10 |
| D1 | worktree `wt-dates` | D1: measure, layout, oracle, five painters, contrast tokens, pins | switch OFF = `main` on the population; switch ON = 0 oracle faults; every run painted where the layout put it in all painters |
| D1b | worktree, with A's fixes | D1's painters (five), contrast ink (G9), the painter-dependent reds, then an attack on layout + painters | every run painted where the layout put it, in the four views and in PPTX / PDF |
| merge | lead, BEFORE B | D1 (layout + painters) applied onto the main tree, archive rebuilt — before B, because B edits `reports/onepager.py` too | both test sets green together |
| B | main tree, after A | D3, D4, the actions, the server's sniff and cap, the tables' columns | derive → export → restore round trips; the 2.2.1 archive run on 2.4 exports; an Excel list's record byte-equal to 2.2's |
| C | main tree, after B | D5 | every control by form and by script; undo; disabled states; rendered in the four views |
| D2 | main tree | D6 | oracle rules for the new marks; contrast computed for every hue, view and tone; five painters agree |
| E | — | whole-unit attack: parity, Law 1, the rendered studio, exports through LibreOffice / poppler / the 2.2 archive | every finding with a reproducer; fixes red first |
| F | lead | versions, archive, gate in chunks, README / USER-GUIDE / DESIGN-SYSTEM, the ADR, the state documents (with #737's merge and runs 2062 / 2064), wheel + nine installers LAST, push, draft PR | the gate's counts; the drift guards |

## Assumptions to attack (QC-3) — status

| # | assumption | status |
|---|---|---|
| 1 | a std-lib replica matches the engine's driving slack | reader's prototype: 0 mismatches in 116,443 values on 29 fixtures; stage A re-proves it in the tree |
| 2 | MPXJ's MSPDI carries Text / Flag definitions with aliases | executed: 83 definitions in the Large Test File, flags written only when true |
| 3 | the archive runs on Python 3.10 | executed: 2.2.1 `--version` and imports under CPython 3.10.20 (installed with uv) |
| 4 | a conversion is quick and bounded | executed by a reader: 1.3–3.4 s, runs under `-Xmx128m`; 9.7 MB `.mpp` gives 23 MB XML |
| 5 | a document that carries its schedule keeps swap / undo / cache working | UNTESTED — stage B's first step |
| 6 | three runs per bar do not cost the slide its capacity | UNTESTED — stage D1's first step (measure before building) |
| 7 | switch OFF equals `main` key for key | UNTESTED — stage D1 |
| 8 | the 2.2.1 archive refuses a format-4 export by name | UNTESTED — stage B |
| 9 | a 23 MB MSPDI parses within the server's time and memory | UNTESTED — stage B measures |
| 10 | CI has Java 17+ for the one real-conversion test and the parity gate's skip accounting is untouched | UNVERIFIED until the first CI run |

## UNVERIFIED (carried into the ADR unless a stage settles it)

- Microsoft Project's own "Save As XML": every MSPDI in the corpus was written by MPXJ, none by MS Project.
- Windows and macOS: Java discovery, the no-console flag, temporary-directory removal — executed on Linux only.
- Real PowerPoint and Acrobat on a 2.4 export; real Calibri.
- Whether SSI floors a negative sub-day slack as the engine does (ADR-0306's standing ask).

## Order as re-planned (2026-12-02, after two container restarts and a model change)

A (built, attacked: 11 findings, 5 to fix) and D1 (layout + oracle + reconcile done; 26 painter-dependent reds
left by design) are on disk. The previous model's limit stopped A's fix and re-verify agents and D1's attack; the
operator ruled "continue using Opus 5.5". Next: A's fixes ∥ D1b (painters) → A's re-verify ∥ D1's attack →
merge → B → C → D2 → E → F. The stage-A attack's findings, reproducers and held list: `<scratchpad>/build/V.md`
and `<scratchpad>/build/V/` (copied into the branch under `docs/STATE/lodestar-2.4-build/wip/notes/`).
