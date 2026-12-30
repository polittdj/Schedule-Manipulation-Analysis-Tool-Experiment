# POLARIS — User Guide

> **Applies to v1.0.59 · updated 2026-07-17.** Written against the v1.0.18 UI; everything below
> still works as described. Major additions since then (full guide refresh pending): **Groups &
> Filters** (`/groups` — MS Project saved filters/groups picked A–Z, interactive prompts,
> Reduce/Highlight modes, session-wide scope), the **`/standards`** Standards & Execution Indices
> page (DCMA-14 + NASA/Acumen-Fuse indices + the ten Schedule Execution Metrics, each with its
> verbatim library formula), find-task-by-name on every Gantt, a per-file switcher on
> single-file pages, and **per-task Gantt non-working-time shading** (ADR-0243 — each row shades
> weekends/holidays per THAT task's own calendar, so a 24-hour task shows no weekend gray).

**POLARIS** — *Program Oversight & Logic Analysis for Risk & Integrity of Schedules* — is a local,
NASA-themed **forensic schedule-analysis** desktop tool (the running app and its browser tab both
carry the POLARIS mark). It ingests native Microsoft Project / Primavera schedules, runs comparative
and forensic analysis (CPM / driving slack, DCMA-14, Acumen Fuse metrics, EVM, manipulation-trend
detection, parity to Acumen Fuse v8.11.0 and SSI), and renders interactive, locally-rendered reports
with a local-AI narrative — **entirely on your machine**. No schedule data ever leaves the box
(CUI-safe).

The report is organized as a **12-chapter "Mission Ops" story** you can walk end to end or jump
around: an **Import** landing and a **Mission Control** wall, then **Act I · Situation** (01 Where we
stand · 02 Can we trust the plan?), **Act II · Diagnosis** (03 What drives the date · 04 How stable is
the path · 05 How it moved · 06 Work piling up · 07 How we execute · 08 Who is overloaded), and
**Act III · Outlook** (09 Where it lands · 10 What changed · 11 What could go wrong · 12 The briefing);
a **Setup** rail off the spine holds the Metric Workbench, Groups & Filters, AI Settings, and the
Metric Dictionary. Each numbered section below maps to that spine.

## 1. Install (once)

```bash
python -m venv .venv
. .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -e .                # installs the `schedule-forensics` launcher command
```

- **Python 3.11+** is required. **Native `.mpp`** ingestion also needs a **Java runtime (JRE/JDK 17+)**
  — Windows: `winget install EclipseAdoptium.Temurin.21.JRE` (or download from
  [adoptium.net](https://adoptium.net)), then restart the tool. **No admin rights?** Download the
  portable JRE *zip* from adoptium.net and extract it into the tool's `tools/jre/` folder — no
  installer, no elevation, no configuration needed. Java is found via `SF_JAVA`/`JAVA_HOME`, PATH,
  `tools/jre/`, or the standard install folders. The vendored MPXJ reader (`tools/mpxj/`) is
  auto-discovered; no Maven/build step. `.xml` (MSPDI) and `.xer` (Primavera) parse with no Java.
- **Local AI is optional.** The narrative works offline with the deterministic Null backend. For
  AI-polished narratives, install [Ollama](https://ollama.com) and pull a model; the in-app **AI
  Settings** panel lists/pulls/selects models. While the project is CLASSIFIED the tool only ever
  reaches a **loopback** model server — never the cloud.

## 2. Launch

- **Terminal:** `schedule-forensics`  (or `python -P -m schedule_forensics.launcher`)
- **Desktop icon:** on Windows run
  `powershell -ExecutionPolicy Bypass -File packaging\windows\Install-Desktop-Shortcut.ps1`
  once (no admin needed) to get a double-clickable **Schedule Forensics** Desktop icon with the
  tool's unique mark — the dark tile with the white ▲, the Gantt waterfall, and the gold
  data-date line (also the browser-tab favicon). Other OSes: see
  [`packaging/`](../packaging/README.md) (Linux `.desktop` + PNG icon, macOS `.command`).

The launcher picks a free **127.0.0.1** port, starts the server, and opens your browser at the
dashboard. Stop it with `Ctrl-C`.

- **Headless exhibit pack:** the companion `schedule-forensics-report` console script renders a
  **deterministic** exhibit pack (SVG/CSV/HTML) with no browser and no server — for scheduled or
  batch report generation. It currently renders from a prebuilt `--payload` (run
  `schedule-forensics-report --help` for the options and exit codes; the `--inputs` path is parked
  pending the CP-basis engine).

## 3. Use the dashboard

1. **Open or import** a schedule from the landing page — drag a file onto the dropzone or click
   **choose a file…** (`.json` `.xml`/`.mspdi` `.xer` `.mpp` `.mpt`, up to **100** at once), or click
   **Load example** to try the bundled sample project instantly. Files are parsed **locally**;
   nothing is uploaded anywhere. Imports honor the file's **project calendar** — work week, hours
   per day, and holidays drive every computed date, float, and day-based threshold (an unreadable
   calendar degrades safely to the standard 8h/Mon-Fri default). Each loaded schedule is listed
   with **Open report**, **Card**, and **Save .json** (exports the normalised schedule as a
   re-openable `.json`, calendar and holidays included).
1a. **Schedule Card** (the **Card** link, `/card/<name>`) — the schedule's one-screen ID card
   (the reference deck's *Metrics* page): the **activity makeup** (normal / milestone / summary),
   the **status split** (complete / in progress / planned), the **completion-performance** split
   (ahead / on schedule / behind), the **primary-constraint distribution** (count + %), and a row
   of **KPI cards** (earliest start, computed finish, data date, % complete, critical-incomplete
   count, to-go activities and milestones, avg days ahead/late, % elapsed since the last finish).
   Every figure is computed from the file and cross-checks against the full report.
1b. **WBS breakdown** (the **WBS** link, `/wbs/<name>`) — the reference deck's *Completion
   Metrics* and *SPI and Earned Schedule* pages as two pivots **by WBS** (grouped on the
   top-level WBS segment). The completion table gives, per WBS group, the activity count and
   % complete, the **ahead / on-schedule / behind** split with average calendar days, the
   longer/shorter-than-planned counts, and the actual-vs-baseline **duration ratio**
   (min/avg/max). Below it, **SPI(t) & Earned Schedule by WBS**: a combo chart of each
   group's count-based **SPI(t)** (bars, red below the 1.0 on-plan line, green at/above) and
   its **Earned Schedule** in working days (line), with a matching table. A group with no
   completions or no baseline finishes reads "—", never a fabricated value. ⬇ Excel / ⬇ Word
   export both pivots.
2. **Analysis** (click a schedule):
   - **DCMA-14 audit** — each of the 14 checks with pass/fail vs threshold and a plain-language
     suggested improvement; failing checks list the offending activities.
   - **Risks, opportunities & concerns** — a severity-ordered finding set (DCMA failures, baseline
     compliance, version-change signals, driving-path opportunity, **logic attached to summary
     tasks**), **each cited (file + UID + task)** with a course of action.
   - **AI narrative** — a cited "story" of the schedule's health (CPM/manipulation trends, audit,
     recommendations). The model only rephrases the cited facts; it never invents a number.
   - **Interactive analysis** — charts (DCMA pass/fail, baseline compliance); an **MS-Project-style
     Gantt grid**: data columns you **add/remove** (UID, dates, baseline dates, duration, floats,
     % complete, resources, WBS…) beside a **timeline** with month ticks — red bars = critical,
     a translucent overlay = progress, diamonds = milestones, thin gray bars = WBS summaries, and
     an amber line at the **data date**; sort any column, **click any row to drill into its full
     metadata + citation**. A separate driving-path Gantt highlights the **driving / secondary /
     tertiary** path to a target UniqueID you enter.
   - **Target activity panel** — when a session-wide Target UID is set (see below), the report
     opens with the target's dates, floats, % complete, flags, and finish-vs-baseline variance,
     and the driving-path trace to it runs automatically.
   - **Working calendar** — the time basis behind the numbers: calendar name, hours/day (exact
     minutes), work week, and holidays, as imported from the file. When the file runs anything
     off that calendar's pattern, the panel names every other calendar the engine honours with
     the activities it touches — an activity's own calendar (the axis its total float is
     measured on), the crews' calendars its bookings are scheduled on, a derived
     `task ∩ crew` calendar where a task calendar meets a crew calendar, and the count of
     elapsed-duration activities that run round the clock. A single-calendar file shows no such
     notice.
   - **Float analysis (low-float bands)** — how much of the to-go work is running out of room:
     incomplete activities at **0 / < 5 / < 10 working days** of total and free float (cumulative
     bands on the schedule's own calendar). A swelling low-float band is the early warning that
     the schedule can no longer absorb slips.
   - **Completion performance** — how the finished work actually performed: the **ahead / on
     schedule / behind** split vs baseline, average days gained/lost, activities longer/shorter
     than planned with the **duration ratio** (min/avg/max), **MEI** (the milestone execution
     index), and the staleness indicator (% of the schedule elapsed since anything finished).
3. **Path Analysis** — the SSI-style workspace: pick a schedule and a **target UniqueID**
   (the session-wide target pre-fills), set your own **secondary / tertiary day-bands**
   (> 0 days of driving slack), and **Trace**. The result reads like SSI: your **data on the
   left** (add/remove columns — UID, name, WBS, tier, slack, start/finish, baseline finish,
   duration, total float, % complete, resources) and a **scalable Gantt on the right**
   (zoom slider = pixels per day, horizontal scroll) with month ticks and the **gold
   data-date line**. Filter rows by tier or name/UID text and **hide 100%-complete** work.
   Dates and bars show the schedule's **as-scheduled stored dates** (completed work sits at
   its actual dates), and the status line reports **trace coverage** — how many of the
   schedule's activities have a logic path to your target. Activities that never appear are
   not lost: they have **no predecessor logic** reaching the target (common in sparse-logic /
   template files); the report's *"dates not supported by logic"* finding names them, and the
   optional **Date-driven** column marks traced tasks whose dates come from manual/stored
   placement instead of logic.
   Below it (and on **every page** once schedules are loaded), **Ask the AI**: pick a scope —
   the **whole workbook** (cross-version facts: trend, manipulation signals, forecasts) or any
   single version — and type a question. Answers are grounded in the engine's computed, cited
   facts, which are always shown with the answer; with no local model active you get the
   matching facts themselves. Three **answer modes** (set in AI Settings) trade rigor for
   latitude: **annotate** — the **default** — keeps the model's answer but **flags** any
   AI-derived figure the engine never computed (a footer marks it); **strict** **discards** any
   answer that contains such an unsourced figure; **interpretive** returns the model's text
   verbatim and is the **only mode that is not figure-gated** (you deliberately opt into raw
   analysis). The standing **"AI can err — verify against citations"** disclaimer rides the panel
   and every answer in every mode.
4. **Trend** (with ≥2 versions loaded, up to 10+): every version ordered by **data date** — the
   per-version headline table (finish / completed / in-progress / critical), the **Net Finish
   Impact across the series**, **trend charts** (project finish, completed, critical, missing
   logic), per-metric **schedule-quality trend** sentences (improving/worsening, best and worst
   version named), and **manipulation-trend signals for each consecutive pair**. Enter a
   **focus UniqueID** to trend a specific activity: its computed finish and % complete per
   version, plus a finish-movement chart.
5. **Bow Wave / CEI** (≥2 versions): per snapshot, the monthly **Activity Finishes** chart —
   gold = baselined to finish, blue = scheduled to finish, green = actually finished, with the
   dashed data-date marker. Step **Prev/Next** through snapshots or press **Auto-play** to watch
   the bow wave of slipped work push right like a movie — the **count axis is locked** to the
   tallest bar across every snapshot, so the wave's growth is real, not rescaled away each frame.
   The **CEI (Current Execution Index)**
   table compares, for each snapshot, what the *previous* snapshot planned to finish in the
   following month vs what this snapshot re-scheduled and what actually finished
   (CEI = completed-on-time ÷ previously planned; 1.00 = executed to plan — an unplanned finish in the month earns no credit).
5a. **Finish & Slippage** (the **Finish &amp; Slippage** link, `/curves`) — the reference deck's
   *Finishes* / *DATA Date Finishes* / *Slippage* pages as line charts on one shared month axis:
   **Finishes** plots the latest version's activities counted by their **baseline** finish month
   (gold) against their **actual / scheduled** finish month (blue) — the gap is the slip, read
   month by month. **DATA Date Finishes** overlays one actual-finish curve per loaded version
   (oldest first by data date) so the bow wave of slipped work shows as a line family pushing
   right. **Slippage** draws, per version, a **start** curve (solid) and a **finish** curve
   (dashed); the whole profile sliding right is the slippage signature. Counts come straight from
   the files' stored dates (actual where present, else scheduled), so the page works on **every**
   loaded version — even one whose network can't be solved — and with a single version (its curves
   alone). ⬇ Excel / ⬇ Word export the per-version monthly counts.
5b. **Critical-Path Evolution** (the **Critical-Path Evolution** link, `/evolution`; ≥2 versions)
   — a **Prev/Next/Auto-play** stepper that walks the versions (oldest first by data date) and
   shows the **critical path** for each: activities that **entered** the path since the prior
   version are green, those that **stayed** are grey, a **▲dur** badge marks a duration change on
   the path, and activities that **left** the path are listed struck through. Each frame's callout
   reports the **finish movement** and the **schedule-optics signals** — durations cut on the path,
   logic links removed — and flags the red-combination of a path *shedding* work while the finish
   holds steady or improves (a slip being absorbed rather than recovered). ⬇ Excel / ⬇ Word export
   the per-version evolution summary.
6. **Forecast** — opens with the reference deck's **Carnac** KPI card row (PBIX page 13):
   earliest start, latest finish (CPM), project duration and remaining duration (working days),
   the **Forecasted End Date** (completion-rate) and **Estimated End Date (ES — to-go)**, average
   tasks/month, **SPI(t)**, Earned Schedule (working days), and the to-go activity count — each
   card reused from the forecast below, "—" when an input is missing. Then three independent
   answers to *"when will it really end?"*: the schedule's own
   **CPM logic**, a **completion-rate extrapolation** (to-go activities at the historical
   completions-per-month pace), and the **earned-schedule IEAC(t)** estimate
   (AT + (PD − ES) / SPI(t)). Each method shows the inputs it used; a method with missing inputs
   shows "—" — never a fabricated date. Methods that disagree are themselves a finding. With ≥2
   versions, the **forecast-drift table** re-runs all three per version — forecasts that keep
   sliding right are the bow-wave signature — and a **forecast-drift animation** (Prev/Next/
   Auto-play, Bow-Wave-style) steps through the versions plotting the three forecasts on a
   **locked date axis** (held fixed across every version), so you watch the forecasts drift
   right with the prior version's markers left as a faint trail.
5b. **Assessment Scorecards** (the **Assessment Scorecards** link, `/scorecards`; chapter 2 "Can we
   trust the plan?") — three named assessment frameworks beside DCMA-14: the **NASA STAT**
   construction checks, the **GAO Schedule Assessment Guide's ten best practices**, and an
   **SRA-readiness gate** (is the file fit for a defensible risk analysis?). Each line is a pass /
   fail / info chip whose figure is drawn **straight from the tool's already-validated metrics** —
   the gate-locked DCMA-14 audit, the logic-integrity checks, and deterministic model scans; nothing
   is re-scored, and a framework line with no numeric pass bar reads as an informational count, never
   a fabricated pass/fail. A **Reserve / buffer sizing** card runs the SRA Monte-Carlo on demand and
   says how much schedule reserve protects a **committed finish date** at P50 / P70 / P80 / P90, plus
   the confidence the committed date is met today. Pick any loaded version to assess; ⬇ Excel / ⬇
   Word export all three scorecards.
6a. **Risk Analysis (SRA)** (the **Risk Analysis (SRA)** link, `/sra`; chapter 11 "What could go
   wrong") — a **Schedule Risk Analysis** workspace: assign each task a **Best-Case / Worst-Case
   duration** and a 0–5 **Risk Ranking Factor**, register discrete risks, and run a **client-side
   Monte-Carlo** to see the finish-date distribution (P10 / P50 / P80 / P90), the contingency
   window, and which activities most often drive the finish. Inputs and outputs round-trip through
   **Excel fill-in templates** (ADR-0209/0211): **export** a pre-formatted `.xlsx` (a Risk Register
   template and a per-task Best/Worst + Factor template), edit it in Excel, and **re-import** it —
   nothing is fabricated (unmatched/summary UIDs, inverted Best>Worst, and incomplete rows are
   skipped and reported in a one-shot banner). The reader is std-lib only; no schedule data leaves
   the machine.
7. **Executive Briefing** — a print-ready diagnostic briefing in the Acumen Fuse style: a workbook
   summary (versions, earliest start, latest completion), the cross-version **Trend Analysis**, a
   per-project summary (dates, % complete/in-progress/planned, milestones/summaries, baseline
   window and **behind/ahead-of-schedule days**), and a per-project **schedule-quality verdict**
   for every DCMA check. Every sentence carries its **file + UID + task** citation; the local AI
   may polish the prose but can never change a number. Use the browser's **Print** for a hand-out.
8. **Compare** (with ≥2 versions loaded): the two most recent versions in data-date order — CPM/
   progress trend and **manipulation-trend signals** (deleted logic, shortened durations, deleted
   tasks, baseline/actual date edits) with the **Net Finish Impact** in calendar days. Honest
   progress shows no false flags.
9. **AI Settings** — choose the backend (local **Ollama**, any local **OpenAI-compatible**
   server such as LM Studio (`127.0.0.1:1234`) or llamafile (`127.0.0.1:8080`), or the offline
   Null), list/pull/select models, the project **classification**, and the **AI answer mode**
   (**annotate** — the default, keeps the answer but flags any AI-derived figure; **strict** —
   an uncomputed figure discards the whole answer; **interpretive** — the model's text verbatim,
   the only ungated mode). Turn on the **cross-check second model**
   (Ollama or OpenAI-compatible) and BOTH local models answer every question independently —
   the engine compares their figures deterministically and reports agreement or names the
   differing numbers. All model endpoints are **loopback-only** — a remote host is refused.
   A persistent banner names any external endpoint when UNCLASSIFIED; the
   tool **fails closed to local** otherwise.
10. **Target UID (header)** — type any activity's UniqueID into the header's **Target UID** box and
   press **Set** to focus the whole session on that activity: the report page opens with its
   **Target activity** panel and auto-runs the driving-path trace to it, the **Trend** page focuses
   on it automatically, and **Compare** shows its computed-finish movement between versions. Leave
   the box blank and press Set (or **Wipe Session**) to clear it. A summary UID is named as such —
   pick one of its activities for a trace.
11. **View themes** — the header's **View** dropdown picks any of **four** complete themes
    (ADR-0195): **Console** (the dark mission-control default), **Daylight** (clean light),
    **Apollo** (retro CRT), and **Jarvis** (the HUD skin). A quick **☀/☾ toggle** beside it
    round-trips between Daylight and the last dark view. The choice is stored locally in your
    browser (`localStorage`) and applies to every page, charts included. Nothing about the
    preference leaves the machine.
12. **Metric Dictionary** (`/help`) — a plain-language definition + formula + source for **every**
    metric the tool emits (also in [`METRIC-DICTIONARY.md`](./METRIC-DICTIONARY.md)).
12a. **Metric Workbench** (the **Metric Workbench** link, `/workbench`) — an Acumen-style,
    **selectable metric library** (ADR-0204): pick any of the tool's metrics and see each one
    evaluated **across every loaded version** in one sortable table, with each metric's
    pass/fail-or-value and its offending activities, and a **⬇ Excel** export. It reuses the same
    computed figures as the report — a fast way to scan one metric family across a whole schedule
    set.
12b. **Margin Dashboard** (the **Margin Dashboard** link, `/margin`; ADR-0222) — the executive
    **NASA Margin & Contingency Burn-Down** + **Margin Erosion Trend** across the loaded monthly
    versions. It measures **effective schedule margin** (the buffer actually protecting the date —
    take out what is left of every activity named "margin", re-run CPM, see how far the finish pulls in) to your selected
    **target milestone** (else the project finish), stacks it with **contingency** (the calendar's
    non-working days — weekends + holidays — to the target), and draws the **NASA Gold-Rule
    requirement** line (30 work-days per program year). A bar turns **red** the month effective margin
    falls below that line — the **trigger for action**. The erosion chart fits a least-squares line to
    margin-vs-time and projects the **zero-margin date** (with R² shown — an honest trend read, not a
    commitment). Name your buffer activities with the word "margin" so the tool can find them.
12c. **One-Pager Timeline** and **One-Pager Compare** (`/onepager`, `/onepager-compare`; ADR-0446,
    ADR-0465, ADR-0539, ADR-0545, ADR-0555) — drop a plain Excel list and get the one-slide swimlane timeline,
    and a PowerPoint of the same slide built from native, editable shapes. The list is one sheet
    with its header in row 1: **A** the swimlane, **B** the task's **Unique ID**, **C** the task or
    milestone, **D** the **start** date, **E** the **finish** date, **F** complete (a status word —
    Complete, Completed, Done, Finished, Closed, Yes, X, TRUE, a check mark ✓ ✔ ☑ ✅, or 100% stored
    as text — draws a check; a number is not read as complete, and Excel keeps a typed 100% as the
    number 1, so the page names that cell). The Unique ID is the number or code that stays with a
    task from one list to the next; row 1's column-B heading (Unique ID, UID, ID, Task ID or
    Activity ID) is what says the column is there, and **Download the template** has it. Head
    column C **Task**, or with any word that does not say dates: under a Unique ID heading in
    column B, a column C whose heading contains Start, Begin, Date, Finish, End, Due, Deadline,
    When, ECD, ETA, Planned, Plan, Forecast, Actual, Baseline or Target is read as the start
    column of a list without Unique IDs, and when such a list then reads as nothing the page
    names that heading. A row
    whose start and finish are the same day, or that has only one date, is a milestone — except
    that a lone month such as Jan 2027 is drawn across the whole month. A list **without** the
    Unique ID column (A swimlane, B name, C start, D finish, E complete) is still read exactly as
    before, and so is the older layout (one date or a range, then the status); the page says so
    when it reads that one, the slide names the column the status was read from, and the upload
    also lets you choose the layout outright.
    **On the slide** (ADR-0545, ADR-0555): a swimlane's name is always set **whole** — it wraps, takes a
    smaller size, and widens the name column when it must; it is never shortened. A bar carries
    its name, its **start date at its left end and its finish date at its right end** — beside
    the bar, or inside it where there is no room beside it (a bar with no room for its dates
    either way keeps both after its name) — and a diamond its name and its
    date. **Nothing runs off the slide and nothing overlaps**: a label that fits neither beside
    nor inside its bar goes on a line of its own under it (a label that still carries both dates
    goes beside its bar or under it, never inside it), a long title or subtitle steps down and
    wraps, and the red data-date line is broken where it would cross a label or a date. **A swimlane
    reads as a waterfall** (LODESTAR 2.9, shared by these pages): items run from top to bottom by
    finish date, then start date, one on a row — two on a row only when that gives fewer slides
    or, where the type would be under 7 points, larger type — and a
    thin line rules off every two swimlanes (under the last only when it is White).
    **A list too
    long for one slide becomes a deck** (#738, LODESTAR 2.5): where one slide could hold it only
    with text under 5 points (two items may share a row first), it is drawn on the fewest slides that keep the text at 5 points or
    more — every row once, nothing left off — each subtitle ends "slide k of n", a swimlane that
    runs on to the next slide is named again with "(continued)", the page draws one slide at a time,
    and ⤓ POWERPOINT holds every slide. A link whose two items stand on different slides is not
    drawn, and the page says which slide each is on. A **date window** leaves the items wholly
    outside it off the slide, ▦ DATA and the Excel export's own list, and names each one; an exported
    file still holds them, with their names and dates (ADR-0584).
    **Compare matches by Unique ID** (ADR-0545): when both lists carry the column a task is matched
    by its id — whatever row it sits on, whatever it is called, whatever swimlane it is under now
    — drawn once under its **current** name, and the rename or the swimlane change is written in
    the **Change log** (the table under the slide, and a sheet of the Excel export) beside how far
    its start and finish moved (start first, since LODESTAR 2.6), in calendar days, with both dates. The slide itself writes no
    variance beside an item: its **CHANGE SUMMARY** column lists each swimlane's changes and says
    how many more are in the change log. A row with no usable Unique ID, and every row of a list
    without the column, is matched by swimlane and name (a rename then reads as one REMOVED and
    one NEW); the page states which way the lists were matched.
    **Logic links:** under the slide controls pick a **From** and a **To** — or click the two items
    on the slide, first the predecessor, then the successor — choose Finish-to-Start (default),
    Start-to-Start, Finish-to-Finish or Start-to-Finish, and **Add logic link**. Add as many pairs as
    you need (up to 200); only the links you add are drawn, on the page and in the PowerPoint, and a link whose
    item is not on the slide is listed as not drawn, with the reason. A link that would close a logic
    loop is refused. **Compare** draws the links between the items' current positions.
    **The slide fills the page** (ADR-0540): fewer items, larger bars and text; more items, smaller
    (past one slide's room, a deck — above). **Every link you ask for is drawn** (ADR-0543): the shortest
    square-cornered route from the predecessor's end to the successor's — out of the item's edge,
    one vertical where the rows differ (placed to pass behind the fewest bars and names), round the
    successor's row when it must run backward — drawn **behind** the bars, diamonds, names and dates it
    passes, so every item stays readable, with its arrowhead and its SS / FF / SF tag on top. Adding
    a link never moves an item, and the PowerPoint draws the same shapes in the same order.
    **The data date** (ADR-0541): the red line on both slides, its caption (`DATA DATE m/d/yy`) and
    its legend entry are drawn at the computer's date unless you set one with the **Data date**
    control above the slide — one setting for both One-Pager pages and every PowerPoint they export
    (the Excel exports carry no date). The subtitle says "Prepared" on the day the slide is made and
    names the data date beside it when the two differ. A slide draws dates from 0002-01-01 to
    9998-12-31 only (#738): a list row dated outside is skipped, by name (in Marco a risk row
    too), and a data date or date window outside is not applied. A year typed 0002 to 0099 in a
    list is a known issue: "3/28/0026" is read as 2026 with no word, and "0026-03-28" is read as
    the year 26 but labelled "3/28/26" on the slide — write every year in full.
    The same two pages ship on their own as **Marco** (`marco/` in the repository) — see below.
13. **Wipe Session** — clears all loaded schedules and derivatives from memory (including the
    Target UID).

### Marco — the One-Pager pages as their own program

**Marco — One-Pager Studio** (LODESTAR until version 3.0.0: ADR-0597; ADR-0539; created by David Politte, david.j.politte@nasa.gov) is
the One-Pager Timeline and the One-Pager Compare as a single file, `marco/Marco.pyz`, that
needs nothing but **Python 3.10 or newer** for an Excel list or an MS Project XML file — no install,
no internet, no AI; a native `.mpp` also needs **Java 17 or newer** and the converter folder
`tools/mpxj` kept beside the archive as `mpxj` (LODESTAR 2.5). Share the whole `marco/` folder
(with `mpxj`, for a `.mpp`); recipients double-click `Marco.bat` (Windows), `Marco.command` (macOS) or
run `sh marco.sh` (Linux) and read `marco/README.md`. It is built from the very modules
Polaris² runs, so both programs draw the same slide from the same list; after changing any of
them, rebuild it with `python tools/lodestar/build_lodestar.py` (a test fails until you do).
Since **LODESTAR 2.0** (ADR-0543) it is a studio of its own rather than a copy of the Polaris²
pages: since **LODESTAR 2.8** a menu bar under the header — **File** (open, add another schedule,
the example, restore a slide, clear, the PowerPoint / Excel / PDF exports, print, quit), **Edit**
(undo, redo, add a task or milestone by hand and remove those, logic links), **View** (the four
views, full screen, the DATA table, the change history and the session log), **Format** (the title,
the date window, the timescale, the swimlane background colour, the bar and milestone colour, the "added by hand" mark; on Compare "Pushed by / Why"), **Data** (Excel columns, risks;
on Compare the swap and driving slack) and **Help** (the tour, the Show me demonstrations, the
keyboard shortcuts, the handling & export-control drawer) — whose entries that need input open a
pane under the bar (Esc closes it); a side panel that holds only what is still required — the file
(PRIOR and CURRENT on Compare) and the example while nothing is drawn, a schedule's swimlane field
and include flag while they are not chosen — and is gone once they are, so the slide takes the
full width (before 2.8 the side panel held the list, the shape, the links and the exports); the
slide redrawn in place on every change (no reload); **Undo / Redo** of the last 60 changes with a session log naming each;
a **Ctrl+K** command palette; a seven-step **Tour** and **Show me** demonstrations that run on a
copy and change nothing; a data-date **slider** whose red line moves as you drag; drag one item
onto another to link them; a DATA drawer, full-screen and **Print** (since LODESTAR 2.5 each slide
on a sheet of its own between its two marking strips in Edge or Chrome, else ONE marked sheet that
says why — `marco/README.md` has the detail); and four views — Bright (the default since LODESTAR 2.6), Dark,
High contrast, Console. Its fonts
and icons are carried inside the archive. With scripting off it still works as plain forms.
It opens on its own **launch page** — Marco the robot, who taps the plan on his clipboard and then points at you
(once, as the page opens; click him to see it again; a small **Pause** stops all of his movement; still under reduced motion), a
three-story hero, **Show me the way** (six
stages ending on a welcome panel that opens either page), **Skip to the studio** and the "go
straight to the studio next time" opt-out, with the lists aboard and the data date as real facts —
and on its first run writes a Desktop shortcut with its own icon (once; `--shortcut` again,
`--no-shortcut` never), as `marco/README.md` explains.
**LODESTAR 2.2** (ADR-0545) reads the six-column template with the **Unique ID** column, matches
Compare's two lists by it, keeps every swimlane name whole and both dates on every label, keeps
everything on the slide, and lists the **change log** in its DATA drawer; a 2.2 export of a
Unique-ID list is in a newer record format that LODESTAR 2.1 does not restore (its README says
exactly what 2.1 does with each kind of file).
**LODESTAR 2.4** (ADR-0555; no 2.3 was released) sets a bar's dates at the bar — the start date at
its left end, the finish date at its right end, beside the bar or inside it where there is no room
beside it — with the name on its own, and sets every text inside a bar in whichever of three inks
contrasts best with that bar's colour. A 2.4 export carries the same record as a 2.2 export: LODESTAR 2.2 and
2.4 each restore the other's PowerPoint, Excel and PDF, each drawing the slide its own way, and
LODESTAR 2.1 does with a 2.4 export what it does with a 2.2 one (the README has the detail).
**LODESTAR 2.5** (#738) reads a schedule — a native `.mpp` (converted only with the converter it was
built with, checked file by file before each conversion) or its MS Project XML (UTF-8 only) — on
either page: you choose its swimlane Text field, the Flag that marks the tasks to draw and up to six
more fields; on Compare, two `.mpp` files and a target task give each task's driving slack to two
decimals. The red line starts at the schedule's **status date** (Compare: the later of the two, since
LODESTAR 2.6; the CURRENT's in 2.5), a typed
data date wins, and the computer's date is used when there is none. A list too long for one slide
becomes a deck, every row drawn once; every printed sheet carries the marking, or the print is ONE
marked sheet that says why; what it reads and restores is bounded (sizes, nesting, rows, and dates
from 0002-01-01 to 9998-12-31), each refusal by name; and its Desktop icon is a compass. A 2.5
export of an Excel list restores in 2.2 and 2.4; a 2.5 export of a schedule is refused by name
there (its record is format 4).
**LODESTAR 2.6** (ADR-0577; build 1 of three) is the quick fixes: a swimlane's CHANGE SUMMARY names each
task once, start before finish; the CUI marking on every PowerPoint slide and PDF page is 9 pt (it was 6);
the studio opens in the Bright view; Compare's red line starts at the later of the two status dates
(an export now records each slot's own, so a restore draws the same date and the reversed-roles warning
shows again); a data date typed into the box is set once, on Enter or leaving it; a swimlane keeps one colour
when the date range starts earlier than the data; and every task table in the DATA drawer and the Excel export
ends with the file each task came from (**Schedule**; **Prior schedule** / **Current schedule** on Compare).
The same shared writers move POLARIS²'s One-Pager PowerPoint and PDF exports with them (9-pt marking, start-first
change text).
**LODESTAR 2.7** (ADR-0578; build 2) names, on Compare, the Unique IDs that pushed each slipped task and why (in the
DATA drawer, the Excel export and the change log, not on the slide), draws one Timeline from up to six schedules, and
puts the fields you add in the Excel export only.
**LODESTAR 2.8** (ADR-0580; build 3) adds tasks and milestones by hand on the Timeline (dashed outline, which Format
can hide on the slide, PowerPoint and PDF), a colour of your choice per swimlane, the same swimlane colours on the
screen as in the PowerPoint, a stronger band of that colour across the chart, and the menu bar. An export with hand items or chosen colours is record format 6, which
2.7 refuses by name.
**LODESTAR 2.8.1** (ADR-0581) adds a White or Grey background per swimlane, an option on Compare to say on the slide, the
PowerPoint and the PDF which Unique IDs pushed each slipped task or why it slipped (off until you switch it on), and keeps the
marking switch in view in a narrow window. A slide that uses either option is record format 7, which 2.8.0 refuses by name.
**LODESTAR 2.9** (ADR-0582) draws each swimlane as a waterfall (above), puts a flagged summary directly above the first of its own
tasks, rules a line between every two swimlanes, and draws a schedule's task whose work stopped for at least one whole
working day as pieces joined by a dotted line, with "Dotted: work stopped" in the legend and the finished part shaded on
the pieces. Excel lists, and POLARIS²'s own two One-Pager pages (which read Excel lists), have no pieces. An export of
a selection with a split task is record format 8, which 2.8.1 refuses by name. An older export restores in the new
order and cannot show stops: load the schedule file.
**LODESTAR 2.10** (ADR-0583) lets you choose the rows above the swimlanes. **Format ▸ Timescale…** gives a top, a middle and a
bottom row. Each shows years, half years, quarters, months, weeks or days, written long or short, or nothing. Years run from
January to December, or from October to September as fiscal years (FY2027 ends September 30, 2027). Set the lists in any
order, then press **Apply** (or Enter in a list): nothing is drawn before that, and one Apply is one step for Undo. If a choice is
refused, the box says why and the lists keep what you chose. The Timeline and the
Compare each keep their own rows, and the PowerPoint, the PDF and Print carry them. Nothing in the swimlanes moves. A row whose
names have no room is written shorter or left out, and the box says so, says why, and says what fits with the rows you
chose. A name of the top row that has no room with its year, because of the red data-date line or because the slide's edge
cuts its half year, quarter or month short, is written without its year, beside names that have theirs; where not even that has
room, or the red line has also taken the year from the name beside it, there is no name, and the box says why. "Back to the usual
timeline" gives years over months again. It also writes the schedule file's own % complete after the name of every bar in
progress, tasks and summaries (`58%`). It looks the same in every swimlane: the number is a small tag, dark on white, and the
finished part of a bar is almost black with a thin white line where it ends, whatever colour the bar has (in the three dark views
the other way round: almost white, with a dark line and a dark tag). A name that runs over it changes colour there;
in the PowerPoint and the PDF the line is left out where a name or a date crosses or touches it. The number can differ from the shading, which ends at the task's Stop date and counts the
time the work stood still; a summary has both since 3.1, below. **Format ▸ Hide % complete** takes the number and the
shading off the slide, the PowerPoint and the PDF; each slide has its own switch, and a finished bar keeps its check. **The
exported file still holds every % complete**: the PowerPoint and the PDF in their hidden record, the Excel file in its open "(restore)" sheet, the
PowerPoint also in the alt text of each bar. Restore needs them, and anyone who has the file can read them. A slide with rows of
its own, or with the % complete hidden, is record format 9, which 2.9.0 refuses by name.
**Marco 3.0** (ADR-0597) is the new name, the robot and the new file names. No slide, date or number changes; every export of
LODESTAR 2.1 or later restores in it, and 2.10.1 restores its exports. LODESTAR's own Desktop shortcut is left alone.
**Marco 3.1** (ADR-0598) shades a summary task's bar: from its start to the file's status date when no work under it is left
undone before that date, else to the first day such work begins (the Start of a task not started, the day the rest of a task in
progress resumes). A finished summary is shaded whole. Where the file does not say enough, there is no shading and the page names
the bar. The legend's words are "Shaded: work done". An older export keeps its plain summaries.
`marco/README.md` says all of it in full, with its limits.

## 4. Verifying a number (forensic use)

Every figure the tool shows is traceable: metrics carry their offending activities, and findings/AI
sentences carry **file + UniqueID + task name**. Cross-version matching is by **UniqueID only** — never
row id, never name — so you can open the cited activity in the parent `.mpp` and confirm it. See
[`PARITY-REPORT.md`](./PARITY-REPORT.md) for how the numbers match Acumen Fuse v8.11.0 and SSI.

## 5. Data sovereignty (CUI)

The tool transfers **no data off the machine**: the server binds 127.0.0.1 only, all viz assets are
bundled locally (no CDN — enforced by an air-gap test), the AI defaults to local and fails closed, and a
network-egress guard fails the build if any forbidden cloud HTTP client enters the runtime. Schedule
files, parsed derivatives, and reports are git-ignored and never committed.

## Exporting to Excel and Word

Every analytical page carries **⬇ Excel / ⬇ Word** links (top right): the report page
(all panels + the full activity grid), Path Analysis (the traced grid — links activate
after you Trace), Trend, Bow Wave/CEI (the CEI table plus every snapshot's monthly
data), Finish &amp; Slippage (the per-version monthly start/finish counts), the WBS
breakdown (both pivots), Critical-Path Evolution (the per-version evolution summary),
Forecast, and Compare (the manipulation signals). Files are generated locally and
download straight from your browser — nothing leaves the machine. The Word files carry the CUI
header and footer in every session; the Excel files' printed header and footer follow the
session's marking — CUI in the default CLASSIFIED session, the page's own Unclassified line once
the session is marked UNCLASSIFIED in AI Settings (#738).

