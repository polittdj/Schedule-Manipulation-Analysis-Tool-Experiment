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
- **G23** (the pair's slack state) The pair's state — the target's Unique ID and the switches "show driving slack" and
  "show the change from PRIOR", both off until the operator turns them on — is held as IDENTICAL COPIES in both
  documents' `OnePagerDoc.slack` (arch's simpler alternative; its probe: v1's session-held state, put in the shared
  snapshot protocol, makes POLARIS²'s `snapshot()` raise AttributeError on every One-Pager GET and export). Swap keeps
  it by construction; undo, both cache keys and the record already carry the documents (D3's "replaced whole" holds
  again); POLARIS²'s `SessionState`, `OnePagerSession`, `OnePagerSnapshot` and every session double gain NOTHING.
  `SlackInfo`: `target`, `show_slack`, `show_change` (the pair's, identical in both), then that document's own
  derivation — `target_name`, `value(task, "std:Name")` of the target in THAT file, shown "Unique ID N (no name)" when
  empty, never the reader's made-up "Task N"; `per_day`, `SlackTable.per_day` (= `Schedule.minutes_per_day`, the
  project calendar's day, the engine's — NEVER `declared_minutes_per_day`); `refusal`, `""` or one of G13's eight
  KINDS, from which the page renders the sentence (no sentence, Unique-ID list or link is stored); `notes`,
  `SlackTable.notes` (page only). Each drawn item holds its value AS SHOWN in `OnePagerItem.slack_days`
  (`SlackTable.days(uid)`: 2 dp, half-up; None off the trace), for v1's `slack_minutes`. A document's slack is
  re-derived WHENEVER the document is derived: a change of the target, of its schedule or of its mapping (new items
  left underived would say "no path"). Swap exchanges the documents and re-derives NOTHING: a side's values and
  refusal depend only on its own file and the target, so swap works on a restored pair too, and v1's "re-check" is the
  new CURRENT's stored refusal (`unknown` when its file lacks the target: nothing drawn). A schedule document loaded
  into a slot takes the pair's state from the other slot's document; an Excel list's document holds none, and nor does
  a Timeline document (driving slack is Compare's, D6). Compare has no per-slot clear today (its "Clear",
  `clear_compare`, empties both slots and the state goes with them); a per-slot clear, if stage C adds one, leaves the
  other document and its copy. COMPARATOR: LODESTAR's slack equals the engine's
  `DrivingSlackResult.driving_slack_days`, two decimals, half-up (G5, G18). The product's Path page shows `int()` of
  it (`web/driving.py:291`; its filter, `:223`): whole days truncated toward zero, so a sub-day negative shows there
  as 0. A PRODUCT discrepancy, reported to the operator separately; the ADR and the README state the difference (lead
  default — the operator's to confirm). Red first: swap on a RESTORED pair keeps the target and both switches; a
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
  `slack`: `{target, show, change}` always, `name`, `day` (minutes per day) and `refusal` (the kind) only while "show
  driving slack" is on (G34). An operator's text is only ever a VALUE, never a JSON key (the key `tasks` is never
  written). A format-4 list NEVER restores through `list_from_record` and the sheet parser: G29's positional reader
  rebuilds it, then the per-row values, `derived`, the fields' keys and labels and the pair's state are laid over it;
  a record whose two copies of that state differ is refused by name. A format-4 record over `MAX_PAYLOAD_BYTES` (8 MB)
  is refused AT EXPORT by name, never written to be refused at restore. Round trip, red first: export → restore gives
  documents equal to the live ones field for field (but `schedule`, None after a restore, and `schedule_digest`,
  `""`), and a second export writes the same record bytes — v1's bytes-only criterion held even where the restored
  ITEMS were fabricated; `tests/reports/test_pptx_libreoffice_interop.py`'s `_slide_of` (every `LodestarState`
  attribute) carries a schedule-fed Compare with a target and both switches through LibreOffice. 2.2.1 and 2.2.2
  (`git show 78685917:` / `92d64277:lodestar/LODESTAR.pyz`, a scratch probe) are RUN on real 2.4 exports of each kind
  (the attack ran synthetic format-4 JSON and .xlsx only: "the record is format 4; this program reads formats 1 and
  2"); the README says "LODESTAR 2.2.x". Format 3 stays reserved for the 2.3 unit
  (`claude/lodestar-app-updates-q4xos3`, unmerged; read at `580e652e` through the GitHub API by the attack). Both
  units touch the format rules, the settings-sheet rows, the Title alt-text keys, `RECORD_2_2` and both cache keys —
  and `OnePagerSession`, `OnePagerSnapshot`, both session classes and CONTENT only if stage B adds a session attribute
  (v2's G23 adds none). Whichever merges second reconciles them; recorded, not built (lead default — the operator's to
  confirm: the sequencing).
- **G25** (pin before change) Before any record code changes, `RECORD_2_2` (the name the 2.3 unit's draft gives the
  same pin) holds byte for byte what the 2.2.2 archive (`git show 92d64277:lodestar/LODESTAR.pyz`, run under
  `python -I`) writes for Unique-ID Excel lists on a Timeline and a Compare slide with links, in all four places a
  record lives: the record JSON, the `payload_tables` output (the LODESTAR, List (restore) and Links (restore) cells),
  `_record`'s settings and the deck's Title-shape description. The oracle is the released program, never this tree
  (QC-1; `RECORD_2_1`'s precedent, derived on the pristine `f9b2a466`): v1 pinned what "this tree" exports — the code
  under change as its own oracle — and only the JSON. Each pin is seen red under the one-key mutant (`"derived": ""`
  written into an Excel list's record) before stage B's first record edit. (The attack found the tree, 2.2.1 and 2.2.2
  equal today on the record, the carrier sheets and the Title settings.)
- **G26** (the Excel carrier) Format 4's per-row VALUES go in a new sheet per slot, keyed like `LIST_SHEETS`:
  "Schedule (restore)", "Prior schedule (restore)", "Current schedule (restore)" — eleven columns: row, Unique ID,
  percent, shape, slack (as shown, G34), value 1–6; every cell a string, as the list sheets' are, `""` where none; one
  row per drawn row (G29), none for a left-out task. Eleven fits `RESTORE_COLUMNS = 13`: one read at today's width,
  `RESTORE_COLUMNS` untouched — v1's sixteen columns came back thirteen wide from `read_xlsx_numbered`, silently
  losing value 5 and the sixth pair. The settings sheet carries, per slot and in today's `"{slot} source"` form,
  two-column rows: `derived`, the lane key, the include key, each extra's key and its label, one row per left-out task
  (`<Unique ID> <kind>`), and on Compare the pair's state as G34 allows. The `List (restore)` sheets keep today's form
  (G29's six columns). A values row whose Unique ID differs from the list row at the same row number is refused by
  name. `_is_export_workbook`'s two-column read still recognises a format-4 export: the new sheets are read only in a
  restore (`payload_from_sheets` tolerant on the list-slot path, strict in a restore). Red first: a round trip with
  SIX extras (red at a thirteen-wide read of v1's sixteen); a 2.4 format-4 .xlsx dropped on a list slot answers "That
  workbook is a LODESTAR export…", never read as a list; a values row given another Unique ID.
- **G27** (a deck that lost its record) A schedule-fed item's alt text gains `shape` and `percent`, written only for
  such an item (`_ids`' precedent: an Excel list's deck stays byte-equal to 2.2's); 2.4's fallback restores them, and
  2.2.x ignores them (`_payload_from_deck` reads named keys only). The Title settings gain the format-4 marker,
  `derived: {slot: "schedule"}`, written only when a slot is schedule-derived. No target, mapping, switch, extra value
  or slack goes into any alt text (law1's constraint, kept). 2.4's fallback rebuilds a marked slot as format 4 and
  reads it with G29's positional reader, never the sheet parser (the decisions do not name the path; Law 2's safe
  direction, since the parser's heuristics are what refuted G29), and NAMES what the deck lost ("the extra fields and
  driving slack were in the record this deck has lost"). 2.2.x restores such a deck's bars without a word, draws a
  one-day task the file does not mark Milestone as a diamond (its shape is lost) and reads the rows with its sheet
  parser (G29's misreading of date-like names), as it does a 2.4 Excel export's `List (restore)` sheet dropped as a
  list: the README says both.
- **G28** (a milestone's date, G4) The items keep the file's STORED start and finish, so every table stays true; the
  LAYOUT draws a task the file marks Milestone (`shape == "milestone"`) at its FINISH — diamond and `Name (m/d/yy)`
  label — whatever its start. `OnePagerItem.milestone` becomes
  `shape == "milestone" or (not shape and start == finish)`: a `"task"` whose dates fall on one day is a bar at the
  layout's 3-pt minimum, never a diamond. A Summary the file also marks Milestone is a milestone (lead default — the
  operator's to confirm), as in the product's main Gantt, which tests `is_milestone` before its summary branch
  (`web/static/app.js:604`). On Compare a row with a file-marked milestone on either side has NO start delta (finish
  only; missing in every table): `_status` never says START_MOVED for a start no diamond stands at. v1's "the file's
  own start appears only as an extra field" is dropped (G34 offers no Start extra; the tables carry the stored start).
  The product itself splits (law2): its main Gantt sets the diamond at the START with the finish as its label
  (`app.js:604-609`), its two path views at the FINISH (`driving_path.js`, `path.js`); MS Project's own default
  milestone bar style is UNVERIFIED (no MS Project here).
- **G29** (the derived rows; v1 REFUTED, see the end) A schedule document is built DIRECTLY from `select()`; its
  `rows` are exactly the tasks `select()` keeps — never a left-out one (the layout may still leave some OFF, as for an
  Excel list) — in the template's six columns: A the lane as `display()` gives it, B the Unique ID, C the name
  (`value(task, "std:Name")`, verbatim, untrimmed), D / E the STORED start and finish as ISO `yyyy-mm-dd`, F blank;
  row 1 holds `UID_HEADER_TEXT`'s six headings. A format-4 list is read back by a POSITIONAL reader with no heuristic
  — no header, layout, Unique-ID-majority, placeholder or date-name test, no trimming, no date swap — so build and
  restore agree by construction; a row it cannot read is a corrupt record, refused by name. An item's `complete` is
  None (F blank); its check is drawn from `percent >= 100` (G8). `select()` also leaves out BY NAME a task with no
  name (`value(task, "std:Name") == ""`; `task.name` cannot tell, the reader makes up "Task N") and a task whose
  stored finish precedes its start: kinds `nameless` and `reversed` (G35). Proof, red first: the population — the 29
  MSPDI fixtures under `tests/fixtures`, with a mapping that selects on every one (include `std:Active`; lane the
  first Text field, else `std:WBS`, else `std:Name`: 2,150 items, at least one per file) — plus hand-built twins the
  corpus cannot supply (its 10,763 task names hold no blank, edge-spaced or date-like one), each red first under the
  mutant it guards: date-like names ("January 2027") and five-digit codes ("45000") on most rows — the sheet parser
  (v1); edge white space — a reader that trims; a blank name, finish before start — a `select()` without the two new
  kinds; a one-day task — a reader that drops `shape`; placeholder names ("TBD", "N/A") — the sheet parser; a
  pre-2000 date — a writer of m/d/yy, not ISO (law2's two further reds). Stage A's three `left_out` pins move by name
  (G35); none of its tests pins a nameless task as selected.
- **G30** (no false sentence about a schedule) A schedule document keeps `uid_column = "B"` — its rows carry the
  column, so every table keeps its Unique IDs (with `""` the Timeline tableset drops that column) — and
  `status_column = ""`. The WORDS switch on `derived == "schedule"` through ONE helper: no sentence a schedule
  document produces cites a spreadsheet column, "the status column" or "a list carries no calendar"; it says "the
  schedule's Unique IDs" / "100 % complete". LODESTAR gets its own Compare explainer (`COMPARE_EXPLAINER` is built at
  import and POLARIS²'s chrome shares it: G32's base-plus-addition). Red first: a census renders every sentence
  function with a schedule document, live and restored, and finds no "column X", "status column" or "carries no
  calendar"; a mutant that bypasses the helper in one function goes red by that function's name.
- **G31** (intake, LODESTAR's alone — G11) The sniff and the dispatch live in LODESTAR-only code (`lodestar/server.py`
  or a module only it imports); POLARIS²'s intake and the shared readers keep their Excel-only behaviour. Kinds by the
  first bytes: `PK\x03\x04` → today's .xlsx path; the OLE2 magic → refused by name as an old Excel (.xls) file when
  its directory (read with std-lib `struct`, never written to disk) holds a `Workbook` stream, else the bridge, then
  `read_mspdi`; a first non-space character `<` in UTF-8 or UTF-16 (mark-aware, or `<\0` / `\0<` with no mark; a
  UTF-32 mark too, law1's addition, so the reader refuses it by its own sentence) → `read_mspdi`, which reads or
  refuses by its own rules (a DOCTYPE, a non-`Project` root, a UTF-16 mark: each by name); anything else → a sentence
  naming .xlsx, .mpp and .xml (today's "not a valid .xlsx" is false once the slot invites a schedule). Body caps are
  fixed per route before a byte is read: the list routes 64 MB plus framing, risks and restore 20 MB plus framing; an
  .xlsx over 20 MB is refused after the read by today's sentence; a 413 names its route's cap (the five body-cap pins
  of `tests/lodestar/test_lodestar_server.py` move by name). The 64 MB is the XML's: the page and the README say a
  .mpp is refused when its XML passes it (the reference .mpp: 9.7 MB → 23.8 MB). ONE schedule upload at a time — its
  multipart parse, conversion and XML parse: every upload to a list route takes the gate before its multipart parse
  (the kind is known only after it), an .xlsx releases it once read, and a second upload meanwhile is refused by name.
  The work runs outside the session lock but ON the request thread, whose errors are silenced (`handle_error`,
  `log_message`): no worker thread, so no default `threading.excepthook` traceback quoting content. The bridge takes
  its own lock in `convert()` BEFORE `capability()` (itself a JVM) and `_private_dir()`, re-checks `_STOPPED` once it
  holds it, and refuses a second conversion by name rather than queue one whose input waits on disk (law1's
  correction; the decisions do not place the lock). It polls the converter's output and stops it once past
  `MAX_SCHEDULE_BYTES`, refused by name (today the size is read only after the JVM exits: up to 180 s of writing).
  Each slot carries a generation number: a result whose slot changed while it was read (a clear, swap, load or
  restore) is refused by name, never committed last-wins (law1's correction; the decisions are silent). A TASK CAP is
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
  where today's page says "gone". `__main__`'s docstring ("…or Quit… every further signal is muted") is reworded to
  what happens: Quit's `stop()` runs on its request thread with signals NOT muted, and a Ctrl+C meanwhile ends
  LODESTAR through main's own `stop()`, which finishes the removal (law1 found it harmless; the decisions are silent;
  the words are made true rather than the behaviour changed). Every LODESTAR test runs with a fresh `_STOPPED` and
  `_LIVE` — one autouse fixture in a new `tests/lodestar/conftest.py` (today only the bridge's own fixture resets
  them) — so an in-process `/quit` cannot make a later test's conversion answer "LODESTAR is stopping" (arch's
  correction, made general); red first: a `/quit` test then a conversion test in one process, without the fixture.
- **G34** (the tables) Only while "show driving slack" is on do the slack VALUES, the target's name and each side's
  day and refusal kind fill a table column (the drawers' included) or leave the program in the record or an export
  (lead default — the operator's to confirm; the alternative: whenever a target is set); the record always carries
  both switches and the target's Unique ID. Values leave AS SHOWN — working days, 2 dp, half-up (G18) — never minutes.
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
  the shared tablesets: a row of a sheet the operator never saw — and keep the Unique ID column; their complete
  columns answer from `percent >= 100`, as the slide's check does (G8), never "—" beside a drawn check (law2's MISSING
  item; the decisions are silent). A change of slack alone is not a change-log entry (D6). Scope: LODESTAR's drawers
  and the shared tablesets; POLARIS² never holds a schedule document.
- **G35** (stage A's API at the edges) The studio offers Text1–Text30 for the swimlane and Flag1–Flag20 for the flag;
  `select()` stays general. G7's six-field cap is enforced where the mapping is built (a seventh is refused by name).
  A schedule item's `percent` is the task's stored % complete (0 when the file stores none, MS Project's own 0 %);
  `None` still means an Excel list. `Selection.left_out` becomes a tuple of `(uid, name, reason)` — `name` is
  `value(task, "std:Name")`, printed "(no name)" when empty; reasons `lane`, `undated`, `inactive`, `nameless`,
  `reversed` — and stage A's three `left_out` pins move by name (`tests/reports/test_schedule_read.py`:
  `test_a_task_or_status_date_this_reader_does_not_read_is_said_never_passed_over`,
  `test_select_takes_the_flagged_tasks_and_names_every_one_it_leaves_out`,
  `test_an_inactive_flagged_task_is_left_out_for_that_alone`). The document keeps `left_out` as (Unique ID, kind); the
  PAGE names each task (Unique ID, name, reason) from the document's schedule while it holds one (after a restore:
  Unique ID and reason, the names needing the file again); a document's `problems` / `notes`, the record and every
  export carry counts and Unique IDs only ("2 flagged tasks left out: Unique ID 809 (no swimlane value), …"). "Left
  out" (by `select()`) and "left off" (by capacity or the window, named in exports today, rightly) stay distinct terms
  in the code. `doc.sheet` is "Schedule" and `doc.source` the upload's file name; the schedule's Title, Subject,
  Author, Company and Manager never enter a document, record, sentence or export, and its title never prefills the
  slide's. Red first: a test greps every carrier's bytes — the PPTX's members (notes and alt text included), the PDF
  (its attachment included), the XLSX's sheets — for a left-out task's name and the file's title (red under a mutant
  that writes the left-out names into `doc.problems`). Two units (Law 2): the slack change between files whose project
  calendars count a day differently is not computed — missing, the note naming both day lengths — and the slide then
  shows no "was" figure either (law2's correction, its omit option; the decisions are silent); a duration extra across
  files whose days differ (`display()`'s day) is shown in each file's own unit, named. Extras display with stage A's
  `display()` (the declared day, 2 dp: 900 minutes on an 8-hour day is `1.88 d`); the ADR names the difference from
  the product's tables (the calendar's day, 1 dp: 1.9). A second slot's mapping is reused by FIELD ID (MS Project's
  fixed constants) — UNVERIFIED for MS Project's own XML (the corpus is MPXJ-written).
- **G36** (memory and caches) `OnePagerDoc.schedule` is `compare=False, hash=False, repr=False`; equality and both
  cache keys use `OnePagerDoc.schedule_digest`, the SHA-256 of the UPLOADED bytes (the .mpp itself: MPXJ's XML is not
  known to be deterministic), kept in memory only — never in a record, export or sentence. Schedules are interned by
  digest: an upload whose digest matches a held Schedule reuses that object (otherwise every re-upload makes a new
  one, and History keeps 60 captures by reference). At most FOUR distinct schedules live across the undo history; a
  capture past that keeps its documents and drops their schedule ("needs the file again", as after a restore).
  `cached_layout` stores the key on a hit. Stage B measures (UNVERIFIED): 60 alternating re-uploads of the largest
  MSPDI in both slots, and a crafted file at the cap.
- **G37** (bytes nobody pins; held) Any change to the PDF's attachment description (`ATTACHMENT_DESC`: "lists, logic
  links, risks") or the custom XML part's constants needs a byte pin WITH a payload first: the switch-OFF pins carry
  none. The part's `format="1"` is the PART's format, not the record's, and is never bumped to 4.
- **What fell in the attack** (v1, attacked 2026-12-02; "re-run" marks a check run again for this text):
  - **G29 REFUTED** (law2, arch; re-run): rows written as v1 ruled re-read to the same items on the corpus, not off
    it. Through `list_from_record`, the real restore door, three date-like names of four ("January 2027", …) come back
    as FABRICATED items — the name the Unique ID, the dates a month's — and "Kickoff" is skipped (`_uid_header`: more
    than half of column C dated reads as a 2.1 list, `reports/onepager.py:960-973`); finish before start comes back
    swapped, a blank name skipped; an ordinary list, the control, comes back equal. And v1's proof population was
    empty: `guess_mapping` selects nothing on 29 of 29 fixtures (nor on any of the 42 tracked MSPDIs the reader reads,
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
| 11 | driving-slack comparator: LODESTAR = the engine, 2 dp, held to SSI; the Path page shows `int()` | executed: G23 |

## UNVERIFIED (carried into the ADR unless a stage settles it)

- Microsoft Project's own "Save As XML": every MSPDI in the corpus was written by MPXJ, none by MS Project.
- Windows and macOS: Java discovery, the no-console flag, temporary-directory removal — executed on Linux only.
- Real PowerPoint and Acrobat on a 2.4 export; real Calibri.
- Whether SSI floors a negative sub-day slack as the engine does (ADR-0306's standing ask).
- Memory, which stage B owes (G31, G36): peak RSS through the real route at the 64 MB cap, one schedule upload at a
  time, and 60 alternating re-uploads of the largest MSPDI (23.8 MB) in both slots under G36's interning and its
  four-schedule bound. Known so far only in parts, each measured at 2–16 MB and extrapolated (the attack's probes,
  tracemalloc or peak deltas; not re-run): the multipart parse about 10.5–12× the body (about 670–770 MB at 64 MB), a
  real MSPDI's tree about 5.6× its bytes, a crafted `<Project>` of tiny elements about 26×. With the number in hand
  the lead rules whether an upload's file part is taken by slicing the body (the email parser then reading the part
  headers only).
- The task and element caps' values, which stage B owes (G31): 400,000 minimal tasks (16.7 MB) read in 7.3 s at a
  343 MB peak (the attack's probe; not re-run); `select`, the layout, `driving_slack` and the target picker at about
  10^6 tasks were not run, and each holds the session lock that Quit waits behind. Until they are measured, the caps
  have no number.

## Order as re-planned (2026-12-02, after two container restarts and a model change)

A (built, attacked: 11 findings, 5 to fix) and D1 (layout + oracle + reconcile done; 26 painter-dependent reds
left by design) are on disk. The previous model's limit stopped A's fix and re-verify agents and D1's attack; the
operator ruled "continue using Opus 5.5". Next: A's fixes ∥ D1b (painters) → A's re-verify ∥ D1's attack →
merge → B → C → D2 → E → F. The stage-A attack's findings, reproducers and held list: `<scratchpad>/build/V.md`
and `<scratchpad>/build/V/` (copied into the branch under `docs/STATE/lodestar-2.4-build/wip/notes/`).
