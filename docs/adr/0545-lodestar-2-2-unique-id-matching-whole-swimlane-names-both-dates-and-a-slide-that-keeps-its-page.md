# ADR-0545 — LODESTAR 2.2: lists matched by Unique ID whatever the row order; swimlane names never abbreviated; both dates on every activity, the variance in the CHANGE SUMMARY and a change log; and a slide on which nothing leaves the page or lies on anything else

**Status:** Accepted · **Date:** 2026-12-01 · **Extends:** ADR-0544 (LODESTAR 2.1 — the slide's record and its
three carriers), ADR-0543 (LODESTAR 2.0 — logic links behind the items), ADR-0539 (the One-Pager intake),
ADR-0527 (the date window), ADR-0524 (the summary strip), ADR-0465 (the Compare page: two lists "matched on the
only key they carry" — swimlane and name; a Unique ID is now the key where both lists carry one) · **Keeps:**
ADR-0543's ruling (no label nudge; links never move an item) and ADR-0544's (column E of the register is the date
of occurrence) · **Ships:** v1.0.300 · LODESTAR 2.2.0 (`lodestar/LODESTAR.pyz`, 54 members) · **Supersedes:** the
draft `docs/STATE/LODESTAR-2.2-CONTRACT-DRAFT.md` (folded in below — Appendix A — and deleted in the same commit)

> **Amended 2026-12-18 by ADR-0575 (LODESTAR 2.5.0, the paged deck) — read this block before the text below.** The text
> is kept as written. Its capacity rule — when the list does not fit, "the LAST rows of the sheet are left off by name"
> (Decisions, "Capacity is ROWS"; FLAG F4: "at capacity rows are left off BY NAME rather than the slide refused") — no
> longer holds for LODESTAR 2.5.0 or for POLARIS²'s One-Pager pages, which share the layout: by the operator's rulings of
> 2026-12-05 (23, 25-28 of the 2.5 build contract, folded into ADR-0575) a slide that is too full goes on to another
> slide, as many as the tasks need, and no task is left off for room (`reports/onepager.py` `Deck`: "every item on
> exactly one of them and NOTHING left off"). What a DATE WINDOW leaves off is still left off and named.

## Context

The operator asked four things on 2026-11-30, with the Compare template attached (A Swimlane Name, B Task,
C Start, D Finish, E Complete; six rows in three swimlanes):

1. swimlane names are NEVER abbreviated;
2. every task shows BOTH the start and the finish date of the most recent schedule; the variance between the
   prior and the current schedule may be noted in the Change Summary;
3. the template gains a **Unique ID** column after column A (A Swimlane Name, B Unique ID, C Task, D Start,
   E Finish, F Complete); the two lists are matched by Unique ID regardless of row order; when a task's name
   differs the CURRENT name is drawn and the change is noted in the change log;
4. nothing flows off the page space and nothing overlaps other information.

Base: `main` @ `f9b2a466` (#734 — ADR-0544, v1.0.299, LODESTAR 2.1.0, 53 members). One layout feeds five
painters (`web/static/lodestar_slide.js`, `onepager.js`, `onepager_compare.js`, `reports/pptx.py`,
`reports/pdf.py`) and Polaris² shares every module, so every decision below holds for both programs.

**What the pristine tree did, measured before any edit.** Rendered in Chromium, the pristine Compare slide cut
swimlane names to two lines with an ellipsis, labelled every item `Name (finish)` followed by a red `+N cal d`
run, and summarised each swimlane as counts and a worst slip. An oracle written for this work by a stage that did
not write the layout (decision 6) judged a seeded population of 324 Timeline + 324 Compare slides on that tree:

| fault class (pristine tree) | Timeline (314 of 324 slides faulted) | Compare (321 of 324) |
|---|---|---|
| the data-date line on a label | 1,809 | 2,751 |
| a text box off the slide | 1,046 | 1,982 |
| a label on a shape that is not its own | 740 | 2,332 |
| a swimlane name cut | 860 | 816 |
| an ellipsis the operator did not type | 860 | 876 |
| a shape off the slide | 646 | 979 |
| text on text | 411 | 963 |
| a swimlane line outside its column | 402 | 398 |
| a swimlane name taller than its band | 266 | 221 |
| the data-date line on a month / year label | 227 | 286 |
| a band below the legend | 130 | 340 |

That is 7,397 faults on the Timeline slides and 11,944 on the Compare slides (the table's own sums; the other
ten classes were absent, so their teeth are hand-built twins). On the tree the layout stage started from — the
Unique-ID column already read — the Compare count was 10,256: a different tree, not a second measurement of
this one. The operator's own six rows: nothing off the slide, no text on text; the data-date line on one to
three labels at every date tried.

**How it was built.** Six read-only readers mapped the intake, the comparison, the layout, the painters, the
session record and the pins; the lead wrote a contract (D1–D7, Appendix A); four refuters attacked its twelve
assumptions before the first edit (the section "The plan was attacked…" below); then one branch
(`claude/lodestar-app-updates-q4xos3`, 49 commits at `303bbff6`) took one stage at a time, each with its own
hand-over notes, red-first record and pushed commits:

| stage | what | last commit |
|---|---|---|
| S0-oracle ∥ S0-data | the advance tables + the independent oracle and its population (red on purpose) ∥ the Unique-ID column read, matched, logged and carried in the record | `c5b06b2c` · `098b8b51` |
| S1-layout | the layout keeps the page (0 faults on 324 + 324) | `c304b8be` |
| S2-painters | the five painters draw the new fields; what each DREW measured | `2298d423` |
| S3-surface | copy, notices, tables, docs, version; the browser proof | `4b37d70c` |
| V1-matching · V2-page-space · V3-guards | three adversarial reviews of `4b37d70c` | — |
| S4a · S4a1 · S4a2 · S4a3 | the data findings: reader, matching, change log and counts | `7f0b82c3` |
| S4b1 · S4b2 · S4b3 · S4b4 | the page findings: label and ghost, legend and caption, two small ones, the label's drop | `a6162e25` |
| V4-recheck → S4c | every finding re-run; two new reader findings fixed | `28e4cf04` |
| S5a · S5b · S5c | the gate · these documents · the wheel and the nine installers | `303bbff6` · this · S5c's |

## Decisions (as built — where the contract's wording differs, this section is the record)

1. **The template and the reader (D1).** `TEMPLATE_HEADER` is `Swimlane Name · Unique ID · Task · Start ·
   Finish · Complete`; the template's rows carry ids 101–106 and the example PRIOR list 101, 102, 103, 105,
   106, 107 (the same task has the same id; 104 is new, 107 removed).
   - **The column is DECLARED by the header row.** The first row with content in A–C is a header whose
     column-B cell, folded to letters and digits, is one of `Unique ID`, `UID`, `ID`, `Task ID`,
     `Activity ID`. There is no reading by content alone: a header-less sheet is never a Unique-ID list (the
     contract's rule (b) fell — see A2).
   - **A heading that says column C holds DATES is believed first**, whatever column B is headed: Start, Begin,
     Date(s), Finish, End, Due, Deadline, When, ECD, ETA and — since the re-check — Planned, Plan, Forecast,
     Actual, Baseline, Target (whole words; "Explanation" is not "plan"). Such a sheet is a list WITHOUT the
     column, read exactly as LODESTAR 2.1 read it, and nothing is said.
   - **Otherwise column C's content decides.** A sheet whose column C names no task on any row is never a
     Unique-ID list. The 2.1 reading is taken only when MORE than half of what column C says reads as dates
     (placeholders such as TBD do not count as names); below that the column is kept and the date-like names
     are named in a note ("…the task name in column C reads as a date (“May 2027”) — kept as the name").
   - **A declared column that draws nothing gives way.** `read_sheet` reads the sheet with the column; when
     that draws no row it reads it without, and returns that reading if it draws, saying so.
   - **A placeholder or an Excel error in column B is no id** (`read_uid`: TBD, N/A, a dash, anything that
     starts with `#`): the row is matched by swimlane and name and the cells are quoted in a note.
   - **A sheet that reads as nothing and has the shape of a Unique-ID list is told what its header must
     read** (which heading was found in B, or that C is headed for dates) — with or without a header row.
   - With the column, B is lifted out and the rest goes through the unchanged 2.1 reading; only the LETTERS in
     sentences move (status column F / E). `OnePagerItem.uid` is the cell as printed; whether an id identifies
     a row is `usable_uids(items)`. The upload reads the workbook five columns wide first — exactly 2.1's call —
     and takes six only for a sheet that declares the column, so a list without it costs and reads what it did.
2. **Matching (D2, rewritten by the attack and again by the review).** (i) Exact duplicate rows collapse.
   (ii) The same usable id in both lists is ONE item whatever its row, name or swimlane: drawn under the
   CURRENT name in the CURRENT swimlane, with `prior_name` (ANY difference between the two name cells —
   `renamed`, or `respelled` when only case, spacing or dash / quote style differs) and `prior_lane`. (iii) An
   id on two DIFFERENT rows of one list identifies none of them (a problem names the rows). (iv) Every leftover
   goes through 2.1's swimlane-and-name rule, except that two rows that EACH carry a usable id never pair by
   name. (v) An id is folded like a name (typographic twins, case, whitespace), digits-only ids drop leading
   zeros, float artefacts print in shortest form (7 = "7" = "07" = 7.0; "1.1" ≠ "1.10"). (vi) **No result
   follows the row order:** under a repeated name the same row pairs first, exactly one prior and one current
   copy on the same dates pair, and more than that is a TIE — every copy DUPLICATE NAME (ambiguous), named by
   its date, never paired by the first row found. (vii) Notices: how the lists were matched (three modes; a
   WARNING when both lists carry ids and none pairs); "N of the M items matched by Unique ID changed their
   name" when most did; a column that is there with no id in it is said to be exactly that.
   A link key for an item with a usable id is `sha256("\x1fuid\x1f" + folded id)[:16]` (the contract's
   `"uid\x1f…"` IS the name key of an item named "7" under a swimlane "UID"); such an item also answers to its
   2.1 name key when links are re-bound, so a list re-dropped with the new column keeps its links.
3. **The change log, and where variance is written (D3).** `change_log(doc)` holds one entry per row that is
   not plainly unchanged: `renamed (was “X”)` / `respelled (was “X”)`, `swimlane was “X”`,
   `moved +46 cal d (9/25/27 to 11/10/27)` for a milestone, `finish +48 cal d (a to b)`, `start −5 cal d (a to
   b)`, `new`, `removed`, `duplicate name — compared with nothing`. No arrow glyph (none of the vendored faces
   carries one).
   - **The per-item variance run leaves the labels** (FLAG F1): blanked where the label is made
     (`_label_for`), not on the placed row, so no phantom width stays in the packing. The ghost and the move
     connector stay. A risk keeps its impact run.
   - **The CHANGE SUMMARY box is its SWIMLANE's**: the counts line (with `worst slip`, `renamed N`, `swimlane
     changed N`), then one line per changed row — renames first, then swimlane moves, then by |finish delta| —
     6.0 pt down to 3.2 pt, wrapped, never an ellipsis; what does not fit is `+N more in the change log`,
     where N is the swimlane's entries in the COMPLETE log minus the lines shown. Over capacity the box counts
     every row of its swimlane, the rows left off included, and the left-off notice says so. A line carries the
     variance without the from / to dates (`Boots 2: finish +48 cal d`) — by decision; the dated sentence is in
     the log.
   - **The log is the whole comparison's** on every surface — a panel on the Polaris² Compare page, a table in
     LODESTAR's DATA drawer, a "Change log" sheet of the Excel export — and a date window never narrows it: the
     counts beside a windowed slide are the window's (ADR-0527), and the page says how many of the log's entries
     are for items the window leaves off.
   - Excel: "Compared items" gains Unique ID, Prior name, Prior swimlane at the END (old columns keep their
     letters); "Per-swimlane summary" gains Renamed and Swimlane changed; the Timeline's table gains a Unique
     ID column for a list that has one.
4. **Labels (D4).** One function for both slides (`slide_label`): `Name (m/d/yy – m/d/yy)` for an activity,
   `Name (m/d/yy)` for a milestone (FLAG F2). CURRENT dates; a REMOVED row shows its prior dates.
5. **Swimlane names whole (D5).** For every swimlane the painted lines, joined by spaces, ARE the name. The
   ladder: the largest size from 12 down to 6 pt in the NARROWEST name column that holds the name (`GUTTERS`
   108 … 210 pt in seven steps — the chart and everything right of it shift, the painters read the layout's
   fields); failing that, sizes down to 4.5 pt, again in the narrowest column that works — never the widest
   column AND the smallest size when a narrower one holds it; failing that, the column needing the fewest rows
   at the smallest size, with blank rows granted only while the rows still fit (they are zero-sum — A6). A word
   is broken, with no mark, only when it is wider than the cell. Widths come from committed per-glyph advance
   tables (`reports/onepager_metrics.py`: IBM Plex Sans 400 / 600, Space Grotesk 600, mono, Helvetica(-Bold)
   through the PDF's own table; the larger wins where one layout feeds several faces) PLUS every kerning pair
   Chromium widens — an upper bound, not the plain advance sum × 1.002 the attack proposed (437 / 434 / 40
   ordered pairs are widened; `(j` by 0.064 em). The link picker (`option_label`, both programs) keeps the
   swimlane part whole and cuts only the item part.
6. **Page space (D6): zero faults, judged by an oracle the layout's author did not write.**
   `tests/reports/page_space_oracle.py` imports ONLY the advance tables from the product; it recomputes every
   width, models every shape exactly (a diamond is its rhombus) and judges ink boxes one em tall. It has 26
   fault kinds — the 21 it started with, and five the reviews added because a slide can be free of
   intersections and still be read wrong: `label_not_by_own_shape`, `label_row_shared`, `marker_on_text`,
   `caption_on_legend`, `label_far_under_shape`. Logic-link shafts, heads and tags are ADVISORIES (FLAG F5).
   - **A label is never clipped** (the flag is gone from the model): beside its CURRENT shape — the side the
     row ends with that shape, never the PRIOR ghost's side — or between ghost and shape when the connector
     clears it, or inside any solid bar, else on rows of its own START-anchored under the current shape,
     wrapped on word boundaries when it must. A label's rows hold no shape. Such a label stands just under the
     ink of its shape's row (`label_drop`: the row's ink + 3 pt + the label's halo and rise, never further than
     the row pitch) — ONE drop per slide, not per shape, because no label line may stand at the height of any
     foreign shape on the row above. There is no slide-wide label cap (A7).
   - **Capacity is ROWS, and one decision for both slides** (`settle_capacity`): the whole list with the whole
     legend when it fits; else the legend's swimlane colour chips give way when that draws more rows (FLAG F6);
     else the LAST rows of the sheet are left off by name (risks first) — `left_off`, counted in the subtitle,
     named in a warning of their own on both programs, in the deck's speaker notes, on a page after the slide in
     the PDF and in the workbook's Notes; they always stay in the record and in every table (FLAG F4).
   - **Furniture.** The title steps down (15 → 5 pt) and wraps inside its zone (up to three lines); the
     subtitle is fitted in what is left (6.2 → 4.0 pt) — the title is preferred, so two long file names give an
     11-pt two-line title over a one-line subtitle; the legend's returned size IS the size its positions
     used, and it takes the rows it needs (its zone grows upward, inside the capacity sum); the caption's zone
     is 7.5 pt so the caption clears the legend's rule and its own data-date symbol; the data-date line is
     drawn between `today_gaps` (it was painted OVER labels — the contract's "advisory" premise was refuted);
     a year label stands beside the data-date marker (`years[].label_x`), or is not drawn in a band too narrow
     to hold it there.
   - **Proof on what was DRAWN, all five painters.** LODESTAR's slide and both Polaris² pages measured in
     Chromium (324 + 324 and 297 + 297 slides painted: 0 faults, 0 lines held only by the squeeze), the PDF
     through poppler (648 real exports: 0 `Tz` squeezes), the deck through LibreOffice → PDF → poppler (8
     subjects in S2, 20 decks in the re-check). The painters hold every line to its exact cell as a backstop
     and the tests assert no line NEEDED it.
7. **The record and its carriers.** The record is format 2 ONLY when a list carries the column, else format 1
   and byte-identical to what LODESTAR 2.1 wrote (pinned). The reader accepts 1 and 2; the Excel carrier goes
   through the same check. The PowerPoint's alt text gains `uid`, `prior_name`, `prior_lane` (written only when
   non-empty), so a deck stripped of its record rebuilds a Unique-ID pair with its rename and its move — and
   the restore sentence names what shapes cannot carry, including that the PRIOR list's ids are rebuilt from
   the CURRENT list's. **Executed, not inferred** (S3, with the committed 2.1.0 archive): LODESTAR 2.1 restores
   a 2.2 export of a list without the column in all three formats; of a Unique-ID list it REFUSES the PDF and
   the PowerPoint by name ("the record is format 2; this program reads format 1.") and opens the Excel export
   as a slide of 0 items. The README says so.
8. **Versions (D7).** LODESTAR 2.2.0 (`web/lodestar_shell.VERSION`), package 1.0.300, the archive 53 → 54
   members (`reports/onepager_metrics.py`). No new runtime dependency; no `round(` site; no network.

## D8 — what the operator will see change

- **Six columns.** The template, the upload help, the tour and the teaching animation show A–F; for a
  Unique-ID list every column letter the slide states moves one to the right ("Complete (column F)"). The
  upload's layout choices carry NO letters any more — the page states the letters it read.
- **One item for a renamed or moved task** (it was REMOVED + NEW), drawn under its current name in its current
  swimlane, with the change in the log; logic links survive a rename.
- **Labels with two dates** on both slides; a milestone shows one. **The red `+N cal d` run is gone** from the
  Compare labels; the legend reads "Slipped (arrow to the later finish)" / "Pulled in (arrow to the earlier
  finish)".
- **CHANGE SUMMARY boxes list the changes**, renames first, and end `+N more in the change log` when they
  cannot hold them all; over capacity they count their whole swimlane.
- **A Change log** on the Polaris² Compare page (a panel), in LODESTAR's DATA drawer and as a sheet of the
  Excel export; new columns at the end of the Excel tables.
- **Swimlane names whole**: more lines, sizes down to 4.5 pt, a swimlane column up to 210 pt wide (the chart
  up to 102 pt narrower), blank rows under a tall name; the link picker shows a long swimlane name whole.
- **Labels in new places.** Never beside or under the prior ghost (on the build's population 1,112 labels on
  270 of 324 Compare slides had stood nearest their ghost); a label with no room beside its shape sits just
  under it on rows of its own, sometimes wrapped; under a date window a row whose current side is beyond the
  edge is labelled at its connector's end.
- **A list too large for one slide leaves its last rows off BY NAME** instead of drawing them off the page:
  the subtitle counts them, a warning "Rows left off the slide — N" lists them, the deck gains speaker notes
  and the PDF a page after the slide. Before that the legend drops its swimlane colour chips and says so.
- **The data-date line is broken** behind labels, tags and month / year labels; a year label stands beside
  the marker; the two Polaris² pages no longer print the small "DD" over the line (the dated caption and the
  legend label it).
- **A long title wraps** (two file names give an 11-pt two-line title) and the subtitle steps down; the legend
  may take more rows; the caption sits 1.2 pt higher above the legend's rule; a single-swimlane slide holds
  115 rows where it held 116.
- **Notices.** "How the lists were matched"; "Repeated Unique IDs" apart from "Duplicate names"; the file
  card's "Unique IDs in column B" or "Unique ID column B (no id in it)"; placeholder ids, date-like names and
  headers the reader did not take, each named.
- **Exports.** The source line smaller or on two lines beside the read-me for long file names; legend text
  about 1 pt lower; NEW / REMOVED boxes a few points wider; a DUPLICATE NAME tag in amber on LODESTAR (it was
  black on a black tint); the PDF's read-me names the risk triangles; alt text carries the ids.
- **Copies of one name on one date that no id tells apart are DUPLICATE NAME** — which is which is never
  decided by the order of the rows.
- **A file name longer than 120 characters** is still cut, and the upload says so. The Polaris² Compare legend
  writes "Prior (ghost)" in plain ink.
- **LODESTAR 2.1 and 2.2 files.** See decision 7: a Unique-ID list's exports are format 2.
- **Version 2.2.0**; "PowerPoint is unverified" is replaced by the operator's own verification of 2026-10-02.

## FLAGS for the operator

| flag | the reading taken | how it is reversed |
|---|---|---|
| **F1** | the variance run leaves the labels (the ask says the variance "can" be noted in the Change Summary — permission, not an order to delete) | `reports/onepager_compare.LABEL_VARIANCE = True` |
| **F2** | a milestone shows ONE date (`6/27/27 – 6/27/27` repeats itself; four of the operator's six rows are milestones) | `reports/onepager.MILESTONE_BOTH_DATES = True` |
| **F3** | the Timeline slide takes the two-date label too (the ask speaks of comparing two schedules) | no constant of its own: one function, `slide_label`, serves both slides |
| **F4** | at capacity rows are left off BY NAME rather than the slide refused | no constant: `settle_capacity` is the one place |
| **F5** | logic-link shafts, heads and type tags stay exempt from "nothing overlaps", pending confirmation that the 2026-10-01 ruling (ADR-0543: no label nudge) survives this ask; the oracle counts and reports them | the oracle's advisory kinds |
| **F6** | the legend drops the swimlane colour chips when keeping them would leave rows off the slide, and says so | `reports/onepager.LEGEND_CHIPS_YIELD = False` |

The contract promised "one constant each"; that holds for F1, F2 and F6 only. F5's numbers on the pristine
population, for the ruling: link shafts on a text 200 (Timeline) / 271 (Compare), heads 33 / 11, type tags on a
text 14 / 8.

Two more things are the operator's to know, though no flag reverses them: **the header price** (a Unique-ID
list must head its task column with a word that does not say dates — "Task" in the template; headed Planned,
Plan, Forecast, Actual, Baseline or Target it is read as a 2.1 list, and when that reads as nothing the page
says which heading to change), and **R3** (open by decision, below).

## The plan was attacked before it was built (QC-3), and what fell

Four refuters, pristine tree, in-memory patches only (`git status` empty after each run).

| # | the contract assumed | verdict | what replaced it |
|---|---|---|---|
| A1 | blank the variance on the placed row; painters need no edit | PARTLY REFUTED | blanked in `_label_for` (blanked later, `CDR (11/10/27)` kept 84 pt of phantom width: 185.9 vs 101.9 pt at 14 pt); the deck reads `impact or delta` for a risk; two read-me literals (they also said "col. D" where the slide said column E) and the legend reworded; a guard that would have looped over zero rows re-aimed with a count |
| A2 | read the column by header (a) or, header-less, by content (b) | PARTLY REFUTED | (a) also needs a column C that does not say dates; (b) DROPPED (it fired on 72 lists 2.1 draws, or turned 384 all-skipped shapes into items named "TBD") — a remedy sentence instead |
| A3 | the record stores rows as read and restores an equal document | PARTLY REFUTED | held for the record; the alt-text fallback lost the ids → the alt text carries them, pinned |
| A4 | a 2.1 record restores byte-equal; FORMAT → 2 | PARTLY REFUTED | a uid-keyed item also answers to its 2.1 key (2 of 2 links lost → 0); the Excel carrier had no format gate; format 2 only for a Unique-ID list |
| A5 | painters carry no gutter literal; one width factor | PARTLY REFUTED | painters held; ~28 layout sites were module constants → per-layout fields, the column chosen BEFORE packing; 0.52 em is short for 11 of 20 measured swimlane names → advance tables |
| A6 | blank rows make a band tall enough | PARTLY REFUTED | blank rows are zero-sum; granted only while the rows fit; 4.5 pt before the widest column |
| A7 | a slide-wide label cap lets every label fit a side | **REFUTED** | 501 Compare labels fit no side at 3.4 pt and the cap is not monotone → no cap; right, left, inside any bar, rows of its own |
| A8 | capacity | PARTLY REFUTED | capacity is ROWS (116 / 102 / 86 for 1 / 8 / 16 swimlanes); a sheet-order suffix found by one shared trial; legend rows inside the sum |
| A9 | the dash, quotes, middle dot and minus are in the vendored faces; arrows are not | HELD | — |
| A10 | every change fits its box | PARTLY REFUTED | "+N more" on 24 % of changed swimlanes → a one-line form, a token longer than a line breaks, the log is the complete record |
| A11 | D2 as worded | **REFUTED** | a re-ordered list read as REMOVED + NEW; a blank new column made every row REMOVED + NEW; "07" ≠ 7 → D2 rewritten (decision 2) |
| A12 | a wrapped label needs a new field in every painter | HELD | `items[].lines` |
| critic | five readings were the operator's, not the plan's | FLAGGED | F1–F5; D8 written |
| critic | "the data-date line behind a haloed label is advisory" | PREMISE REFUTED | the line was painted OVER labels (on 71 of 88 weekly data dates on the operator's rows) → `today_gaps`, a fault |
| critic | D5 covers the slide | CHANGED | the link picker cut the swimlane name too |
| critic | proof on LODESTAR's SVG and the PDF | CHANGED | all five painters; widths from a table the oracle does not share with the layout; ink boxes (a `<text>` bbox is 1.25–1.45 em tall and reads red on the pristine slide for the wrong reason) |

**What fell during the build** (each stage attacked its own plan; the full records are the stage notes):

- *S0-data* — "say the remedy for any Unique-ID-shaped row": it spoke to six Acumen metric-history reports of
  the committed intake (21–31 of 763 rows have the shape); a majority rule replaced it. "Later rows lose a
  repeated id": the id is kept as printed and `usable_uids` decides.
- *S0-oracle* — "the advance sum × 1.002 bounds the paint": kerning widens pairs; the bound adds them.
- *S1* — capacity through the web's window channel (done inside both builders instead: every caller gets a slide
  that keeps the page); a legend that moves with the name column (circular; fixed at x = 108); a 6.5-pt caption
  zone (it cost a row of capacity; 6.3 — later 7.5, knowingly); "40 one-row swimlanes fit" (39: legend rows are
  in the sum); two re-derived pins that had been passing on float dust (497.70000000000005 > 497.7).
- *S2* — "LibreOffice pins a tall text block to its box's top" (written into a comment before it was tested;
  refuted — it is a constant 0.05-em offset for Carlito); "`getBBox()` is the advance" (it is the ink); and a
  CROSS-STAGE find: ~850 labels inside their bars and 273 NEW / REMOVED tags were reserved in the regular or
  mono face while the exporters set them bold — the contract's "the larger wins" had not been applied there.
- *S3* — "the Change log table fits its panel" (1,496 px in a 1,440-px viewport in the mono view; found by
  rendering); "`document.fonts.check` says the face is loaded" (true for a family no rule declares); "every pin
  S2's edits moved was re-derived" (`test_r11_panel_contract.py` was not — a `-k` filter is a population).
- *S4a1* — "the reviewer's two rules lose no list 2.1 drew": 129 of 6,000 lost → the second reading (0 on three
  seeds). "Count every filled cell": placeholders turned an undecided-starts list into items named after dates.
- *S4a2* — "a strict tie rule is enough": a list compared with itself read its own twins as duplicates → the
  same-row rule; the first mutation twin for the 2.1 digest was toothless and was replaced.
- *S4a3* — a note of its own for what the boxes count (an existing pin showed it filed as an assumption); "the
  window notices stay true"; "the log is shown wherever there are two lists".
- *S4b1* — the oracle passed slides a reader gets wrong: adjacency is a rule of its own. "A taller row never
  lowers the connector": refuted by a brute-force grid.
- *S4b2* — "7.2 pt is enough" (poppler reads the PDF's caption 0.1 pt lower: 7.5); three twins that were GREEN
  under their mutation (the witness slide did not exercise the class); "the triangle is every painter's"
  (LODESTAR only).
- *S4b4* — a drop per shape (the oracle's own row rule forbids it: one per slide).
- *S4c* — "nothing a 2.2 user wants is lost" (the header price); "existing tests keep pinning what they name"
  (four fixtures were headed Planned / Actual / Baseline: one twin went red and three tests stayed green for
  the wrong reason — found by a census of what the tests READ, re-headed, and held there by a guard).
- *The lead* — his own guard for S4c ("a column-C heading that also names a task is not a date heading") was
  written at 08:30Z and WITHDRAWN at 09:15Z after he attacked it: it would have handed "Task Start" /
  "Milestone Date" back to the silent misreading. The price without it is loud and has a remedy.

## The adversarial review: what was found, what was fixed, what stays open

Three reviewers read `4b37d70c` with their own harnesses (a real server and their own workbook writer; ink
boxes from canvas metrics; the guards). A fourth re-ran every probe on `a6162e25`.

| finding | severity | state | by |
|---|---|---|---|
| V1-F1 one date-like task NAME ("May 2027") flipped a whole Unique-ID list to the 2.1 reading | major | FIXED — the majority rule | S4a1 |
| V1-F2 a placeholder / `#N/A` in the id column fused two unrelated tasks (a fabricated +203-day slip as the slide's headline) | major | FIXED — `read_uid`; 24 tests red first | S4a `85871bdd` |
| V1-F3 a Unique-ID header the rule does not know read as nothing, with no sentence | minor | FIXED — the remedy sentence (the list still reads as nothing, by design) | S4a1 `b14f2209` |
| V1-F4 a stripped deck rebuilds the PRIOR list with the CURRENT list's ids | minor | SAID, not removed — the restore sentence names it | S4a2 `d8e3cbe8` |
| V1-F5 a finish-only 2.1 list headed "Activity ID" read as nothing (a regression against 2.1) | major | FIXED — 36 → 0 of 6,000 generated workbooks uploaded to both trees, three seeds | S4a1 |
| V1-F6 the row order decided WHICH id was reported removed among twins | minor | FIXED — 169 → 0 order-dependent pairs of 6,000, three seeds; lists without ids byte-identical to 2.1 | S4a2 `66698d28` |
| V1-F7 "0 of the 0 matched item(s) are paired by the Unique ID", at INFO | minor | FIXED — a warning that says no id pairs | S4a2 `85badf29` |
| V2-F1 a slipped milestone's label set beside the PRIOR ghost | major | FIXED — 1,112 labels on 270 slides; oracle rule added | S4b1 |
| V2-F2 a label on rows of its own under the ghost, on a row another item's shapes hold | major | FIXED — a label's rows hold no shape; oracle rule added | S4b1 |
| V2-F3 the data-date triangle on a year label | minor | FIXED — `years[].label_x`, five painters | S4b2 |
| V2-F4 34 swimlanes: a whole swimlane left off because the legend repeats the names | major | FIXED — F6; population rows left off 439 → 344 and 482 → 338 | S4b2 |
| V2-F5 the caption on the legend's rule and its data-date symbol | minor | FIXED — caption zone 7.5 | S4b2 |
| V2-P1 a file name cut at 120 characters with no mark (pre-existing) | minor | SAID at upload; no mark on the slide — OPEN | S4b3 `2c8915e5` |
| V2-P2 Polaris² legend: "Prior (ghost)" drawn with a dashed stroke (pre-existing) | minor | FIXED — one CSS rule | S4b3 `19064915` |
| V3-F1 "neither list has a Unique ID column" beside a card saying "Unique IDs in column B" | minor | FIXED — one true statement on both | S4a2 |
| V3-F2 "the Change log holds every change, drawn or not" was false under a date window | major | FIXED — the log is the whole comparison's on three surfaces | S4a3 |
| V3-F3 over capacity the box reported the DRAWN rows' counts (a +403-day slip named nowhere on the slide) | major | FIXED — the box is its swimlane's | S4a3 `6559b153` |
| the lead's: an own-row label a whole row pitch under its shape (up to 139 pt) | major | FIXED — largest drop 138.8 → 25.8 pt; 657 of 848 labels rose; nothing packed differently | S4b4 |
| V4-R1 a finish-only 2.1 list with ONE stray word in column C drawn as one item named after it | major, narrow | FIXED — a heading for dates is believed | S4c |
| V4-R2 a 2.1 list headed "Task ID · Planned · Forecast" with half its starts unreadable drawn as items named after its dates (a regression S4a1's majority rule introduced) | major, narrow | FIXED — same root cause, six words | S4c `28e4cf04` |
| V4-R3 under a date window, a row whose current date is beyond the window: the label stands under the one shape on the row, the ghost | minor | **OPEN by decision** | — |

The re-check also proved each fix stage's tests have teeth (a scratch copy mutated one rule at a time; each
mutant red by name) and found two of its own simpler mutants EQUIVALENT (no test gap). After S4c, 6,000
generated workbooks × 3 seeds, each uploaded as a real `.xlsx` to this tree and to the 2.1 tree: identical to
2.1's reading on 5,674 / 5,651 / 5,669; "2.1 drew items, 2.2 draws other items" 250 → 123 (seed 7); "2.1 drew,
2.2 nothing" 0 on all three.

## Verification — the gate on the fixed tree (S5a, `d8b22de4` = `28e4cf04`'s `src` + the rebuilt archive)

Statics: `ruff check .` 0 · `ruff format --check .` 0 (1,449 files) · `mypy src/` 0 (190 files) · `bandit -q -r
src` exit 0 · `node --check` 69 of 69 scripts, per file.

The whole suite as **17 chunks, one pytest process at a time, nothing deselected** — a SUM of chunks, each
junit count equal to its own summary line, and the sum equal to the collected count:

| | tests | passed | failed | skipped | xfailed |
|---|---|---|---|---|---|
| `tests/web` (8 chunks of at most 37 files) | 2,828 | 2,822 | 3 | 3 | 0 |
| everything else (9 chunks) | 5,093 | 4,974 | 8 | 5 | 106 |
| **sum** | **7,921** | **7,796** | **11** | **8** | **106** |

The parity marker selects 271 tests; all 271 passed inside their chunks (no separate `-m parity` run was made).
The 11 reds, none a failure of this branch and none "fixed" by loosening anything:

| reds | cause | whose |
|---|---|---|
| 4 installer wheel-lockstep tests | the installers embed 1.0.299; `src` is 1.0.300 | S5c (the packaging stage) |
| 2 version pins (HANDOFF's top section; the kickoff prompt's closing line) | they said 1.0.299 | this stage — green with this commit |
| 2 `pdfdetach` tests | this container's `/usr/local/bin/pdfdetach` is a shell shim that quotes names and refuses to save; identical on a fresh archive of `main`; the same claim read through pypdf holds on the branch | environment |
| `test_r10_performance_contract…[jarvis]` | `[20, 19]`: two toolbar glyphs fall back to two fonts one pixel apart at 11 px; identical on `main` | container fonts |
| `test_onepager_caption_browser` [3], [40] | the caption's FONT BOX 0.522 pt over the band on `/onepager`; the same margin on `main` (its ink is clear) | container fonts |

The three browser reds (the table's last two rows) DO run in CI. (Corrected by the lead at close-out: the gate
stage wrote "in no CI job", and that was false.) The `browser` job runs every module `tools/browser_modules.py`
finds — 66 on this tree, `tests/web/test_onepager_caption_browser.py` and
`tests/web/test_r10_performance_contract.py` among them — and that job was GREEN on `main`'s head `f9b2a466`:
with the runner's fonts all three pass on `main`, and with this container's fonts they fail on `main`'s tree
too. Whether they pass on THIS branch is the pull request's own `browser` run to say (UNVERIFIED until it has
run); the job is not in `check`'s `needs`.

**Packaging (S5c, `d29a3738`; the closing commit `f320b098` has the same tree).** The wheel
`schedule_forensics-1.0.300` holds 282 package files, byte-equal to `src`'s 282; the nine installers were
regenerated from it. `tests/installer`: 4 failed / 68 passed / 3 skipped before, 75 passed and 0 skipped after
(the three converter-pin tests skip in a shallow clone; the clone was unshallowed first).
`build_lodestar.py --check` says the archive is current.

**CI, round 1 (pull request #735, head `f2a5cd5d`, run 46635517998, 2026-12-01).** `cui-guard`, the installer
smoke (`linux`, `windows`): green. The `browser` job's census — every module `tools/browser_modules.py` finds —
**769 passed, 2 xfailed** on the runner's fonts: the caption-browser pair and `test_r10…[jarvis]`, red in the
build container, are GREEN in CI on this branch, so they were the container's fonts and nothing else. The job
still failed, in its LibreOffice step, on a test this branch had not touched
(`tests/reports/test_pptx_libreoffice_interop.py`, byte-identical to `main`'s): it pinned "a LibreOffice
re-save DROPS the item shapes' alt text", measured on LibreOffice 24.2 — and the runner image had moved from
Ubuntu 24.04 (LibreOffice 24.2.7; `main`'s last run, 2026-10-02) to Ubuntu 26.04 (LibreOffice **26.2.7.3**),
whose export KEEPS it: 5 of 5 records came back, each equal to the record as written (compared from the job's
own log). On the build container's LibreOffice 24.2.7.2 the same test passes on this branch. NOT measured:
`main`'s tree under 26.2 — no such LibreOffice here, and `main`'s CI has not run since the image moved. The pin
was re-derived BY VERSION (up to 24.2 drops, from 26.2 keeps and must equal what was written, a version between
them is refused as unmeasured), with a unit test of the rule and two mutants red by name on the real instrument
(24.2 claimed to keep: the re-save test and the rule test; 26.2 taken off the keeping side: the rule test).
The 26.2 side's green is CI's to show on the next head.

The documents stage then changed no `src` file and re-ran, on its own tree: `ruff check .` / `ruff format
--check .` / `mypy src/` / `bandit` all 0; the state-doc guard, the standing-rules guard and `tests/audit` —
34 passed, 106 xfailed (the two version pins green; the kickoff pin's regex reads 0544 / 1.0.299 on the
previous text and 0545 / 1.0.300 on this one); `tests/guards` and the dictionary doc-sync test — 417 passed, 2
skipped; `tests/reports` + `tests/lodestar` without the browser modules — 1,588 passed (the two `pdfdetach`
tests deselected).

## The three container restarts, and what they cost

| when (2026-12-01) | what was running | what was lost |
|---|---|---|
| ~00:30Z | S3-surface, on its LAST step — the whole `tests/web`, two halves in parallel (pytest died with exit 137) | S3's whole-`tests/web` result: it never existed. The tree survived; the lead committed it as left (`4b37d70c`) with only the two ruff checks run on it |
| ~01:20Z | reviewer V3-guards, ~14 minutes into the whole `tests/web` in one process | the rest of V3's review (its F1–F3 and one completed run survived on disk) |
| ~01:42Z | S4a-fix-data, validating a change on the reviewer's fuzz — NO `tests/web` run in progress; the machine came back on a different kernel image | the stage: one finding was committed (`85871bdd`), the work on two more was uncommitted in the tree (the lead committed it unverified as `e262a73c`; S4a1 read, verified and finished it) |

The two test runs died at different tests, and the third restart came with no test running: the restarts read
as the platform's, not a test's. **The cause is UNKNOWN.** What they changed: no stage after them ran
`tests/web` as one process (S5a's eight chunks were the first time anyone saw the last tenth of that
directory on this branch — green); the one planned fix stage became small ones, one group of findings each
(nine in the end); every stage wrote its notes file FIRST and pushed a checkpoint commit after every
self-contained step; the build script was rewritten after each restart. (The history also holds two more
commits the lead made of a RUNNING stage's in-flight edits, `3e305201` and `54f3a295`, each marked UNVERIFIED
and verified by the stage's own later runs.) No restart came between 01:42Z and the end of the gate (10:30Z).

## Open, by decision or by scope

1. **R3** — under a date window, a row whose current date lies beyond the window draws only its PRIOR ghost
   and a connector to the edge; a label held inside the chart can stand under that ghost. Placement was not
   changed for it.
2. **The header price** (FLAGS, above). How often a real Unique-ID list heads its task column with one of the
   six words: UNVERIFIED.
3. **The same two lists under a start column with NO date heading** (blank, or a word the reader does not
   know): still read as Unique-ID lists — a tie draws items named after their dates WITH the "kept as the
   name" note; one stray word draws one item with no note. Residual in the fuzz (seed 7): 123 sheets where 2.1
   drew items and 2.2 draws other items — 104 under a column C headed Task / Name / Title / Description (the
   feature itself), 19 under a blank heading (17 noted, 2 not). "The 2.1 reading wins when it draws MORE rows"
   was measured (123 → 109) and neither built nor ruled. "By" is a date word for the layout detector and not
   for column C; plurals ("Actuals") are not date headings.
4. A hand-typed id that starts with `#` (`#12`) reads as blank and is quoted in the note — the ruling as
   written; one line narrows it to Excel's error spellings.
5. The tie rule's price: twins on one date read "ambiguous" where a canonical pick would read "unchanged +
   removed". When two slips TIE for the worst, the name shown follows the sheet (2.1's rule; the 2.1 digest
   holds it). An id-less row typed twice in two spellings is drawn in the first row's spelling.
6. A stripped deck still REBUILDS the prior ids from the current ones (said in the restore sentence); a
   `prior_uid` in the shape record would remove the loss — a layout-record change, not done.
7. A swimlane with NO row on the slide has no band and so no box (its changes are in the subtitle's totals,
   the notices, the tables and the log). The deck's notes and the PDF's annex do not carry the "boxes count
   every row" sentence. Under a window a box's counts are the window's and its last line the whole log's.
8. Nine of 700 complete-item checks in the Compare population still stand nearer the ghost than the current
   shape. An own-row label is START-anchored by every painter, so in a face narrower than the one it was
   reserved in it ends short of the chart's edge. On roomy slides a one-line own-row label no longer needs the
   row it reserves (kept: "packs nothing differently"). One more label touches a link's type tag (29 → 30).
9. A year label is NOT DRAWN in a band too narrow to hold it beside the marker (3 of 895 labelled Timeline
   bands in the population). The legend's own "Data date" symbol still pokes 0.5 pt above the legend's rule.
   The legend-chips sentence is filed under "Read with an assumption". While the scrubber drags the data date,
   gaps and year labels wait for the next server layout.
10. A file name cut at 120 characters carries no persistent mark on the slide or in the exports (a note added
    at upload would not survive export → restore without a record-format change); the restore path's own
    120-character cuts were read, not executed.
11. A wrapped label can break inside its date range (`… (11/30/28 –` / `12/31/28)`): whole, but ugly.
12. Outside what holds: a single-WORD swimlane name of ~600 characters, a title of 2,000 or a subtitle of
    3,000 (the header zone overflows; nothing is cut).
13. LODESTAR lists the change log only in the DATA drawer (Polaris² shows a panel); the takeaway line and the
    DATA button's label point at it. Polaris²'s per-swimlane summary table (ADR-0465) is ~2,100 px wide inside
    its scroll wrapper with an 85-character name — pre-existing, unchanged.
14. **User docs.** `lodestar/README.md` and `docs/USER-GUIDE.md` §12c were written by S3, before the fixes;
    the fix stages report nothing in them FALSE, and they are SILENT on: placeholder ids; the majority rule
    and the second reading; the tie rule; the matching warning; the box counting left-off rows; the log under
    a window; the 120-character notice; F6. This ADR is where those rules are written down. (The date-heading
    rule — the header price — was added to both by the lead at close-out: it is the one a list's author can
    trip over.) `docs/DESIGN-SYSTEM.md` §7c does carry the placement, legend, caption and year-label rules.
15. CI does not measure the exports: `tests/reports/test_onepager_painters_render.py` skips where `pdftotext`
    / `soffice` are absent and the workflow names one LibreOffice module by hand — not edited here. The two new
    page-space browser modules add about five minutes to the browser job.
16. The es / fr / de / pt wording of the three new catalog entries is unreviewed; the fix stages' new
    data-bearing sentences have no catalog entry.
17. `.claude/skills/full-gate/SKILL.md` still says the parity marker selects 49 tests (it selects 271).
18. **A sentence that is true of LibreOffice 24.2 and stale for 26.2.** The studio's help
    (`web/lodestar_studio.py`: "LibreOffice's export keeps the record and drops the alt text") and
    `lodestar/README.md` ("was measured keeping the record and dropping the alt text") describe the 24.2
    measurement; 26.2 keeps both (CI round 1, above). Restore is unaffected — it reads the record first, as it
    does for a deck PowerPoint re-saved. Not edited: the sentence is in `src`, and a `src` edit re-packs the
    archive, the wheel and the nine installers for a parenthesis. The next `src` change should carry it.

## UNVERIFIED

- **Real PowerPoint.** Nothing built here was opened in PowerPoint. The deck was read as XML and rendered
  through LibreOffice (Carlito). Three things follow: where PowerPoint sets Calibri's baseline (LibreOffice sets
  Carlito 0.40 em under a box's centre against the painters' 0.35 — with that offset left in, LibreOffice's own
  render has em-box contacts of ≤ 0.3 pt where the layout leaves 0.1–0.15 pt; ink does not touch; one constant,
  `pptx._BASE_F`, moves every deck box); whether PowerPoint opens a deck with the new notes parts without a
  repair prompt (they were written from the schema; LibreOffice reads them); and the operator's verification of
  2026-10-02 was of a 2.1 deck.
- **Acrobat**, and any PDF renderer but poppler.
- **Windows and macOS; real Calibri and Segoe UI** (the Polaris² pages and the deck are sized for the wider of
  IBM Plex Sans and Helvetica; Carlito measured narrower). Chromium 158 only. The three container-font reds
  above on the operator's fonts.
- **Excel-authored id cells** (no Excel here: number formats, 000-padding and scientific notation are inferred
  from the intake's workbooks; the reader ignores styles either way).
- **The CI-only legs**: the coverage gates, pip-audit, Python 3.13, the `floor` job, the installer smoke.
- A 2.1 PROGRAM opening 2.2 exports was executed in a scratch probe, not as a committed test (the 2.1 archive
  leaves the tree with this release).
- Each chunk of the gate ran ONCE; a pass is one sample.
- The cause of the restarts.

## Deferred

A committed browser test for LODESTAR's second hit rectangle (own-row labels) and for a LATE web font's refit;
the deck population through LibreOffice (20 decks, not 648); an END-anchored own-row label; a `prior_uid` in the
shape record; a visible change-log card in LODESTAR; a persistent mark for a cut file name; the user-doc
sentences of open item 14; the CI workflow's export step; the stale skill line.

## Consequences

- The slide's geometry moved on purpose: every pin that named an old position, capacity or digest was
  re-derived with a dated comment saying why (ADR-0545), by field diff against the previous tree and, for the
  two pristine digests, by recomputing on the pristine tree — never by pasting a new hash. The window test's
  three digests are four.
- 22 `src` files changed (21 modified, `reports/onepager_metrics.py` added: +5,603 / −1,622 lines); 24 new
  test modules and three test helpers; `tests/` +17,237 lines. `tests/audit` is byte-identical to `main`'s.
- `lodestar/LODESTAR.pyz` was rebuilt at `d8b22de4` (1,226,272 bytes, 54 members); the wheel and the nine
  installers were rebuilt LAST, at `d29a3738` (Verification, above).
- A reader that decides "is this a Unique-ID list" from a heading and a column's content has a boundary, and
  this one is measured against 2.1 rather than argued: 18,000 generated workbooks (6,000 × three seeds), each
  uploaded as a real `.xlsx` to both trees — zero lists that 2.1 drew read as nothing, and the residual where
  the two readings differ is counted and named above.

## Appendix A — the lead's contract as written before the build (2026-11-30)

*Folded from `docs/STATE/LODESTAR-2.2-CONTRACT-DRAFT.md`, which is deleted with this ADR: its text below is
that file's, line for line, with only its headings demoted two levels and its blank-line runs closed. It is
the PLAN — where the sections above differ, they are the record. Its `file:line` pointers are the pristine
tree's, and the recon and attack files it names lived in the session's scratch directory, not in the
repository.*

### LODESTAR 2.2 — the lead's contract (DRAFT, durable copy; the close-out folds this into ADR-0545 and deletes this file)

> Session 2026-11-30. Recon and attack reports lived in the session scratchpad; the decisive findings are in the AMENDMENTS below.

Operator request 2026-11-30 (Compare template attached: A Swimlane Name, B Task, C Start, D Finish, E Complete):
(1) swimlane names NEVER abbreviated; (2) every task shows BOTH start and finish of the most recent schedule,
variance prior→current goes in the Change Summary; (3) template gains "Unique ID" after column A, lists are
matched by Unique ID regardless of row order, a differing name draws the CURRENT name and the change is noted in
the change log; (4) nothing flows off the page, nothing overlaps.
Recon (full reader reports, file:line evidence): <scratchpad>/recon/R1-intake.md, R2-compare.md, R3-layout.md,
R4-painters.md, R5-session.md, R6-pins.md. One layout, five painters (lodestar_slide.js, onepager.js,
onepager_compare.js, reports/pptx.py, reports/pdf.py); Polaris² shares every module.

#### D1 — template and reader
- TEMPLATE_HEADER = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete"); TEMPLATE_ROWS and
  EXAMPLE_PRIOR_ROWS carry Unique IDs (same task = same ID in the example pair). _TEMPLATE_HEAD follows.
  ONEPAGER_COLUMNS 5 → 6.
- A Unique-ID column is read when (a) row 1 is a header whose column-B cell, folded to letters/digits, is one of
  uniqueid | uid | id | taskid | activityid, or (b) there is no such header and for every content row column C does
  not read as a date while column D does (the legacy read would fail on every row). Then every legacy column sits one
  to the right (works for both START_FINISH and DATE_STATUS). Legacy 5-column lists read exactly as today.
- OnePagerItem gains `uid: str = ""` AFTER `key`. A UID is the cell's text, trimmed; a whole number prints without
  ".0"; it is compared casefolded with whitespace collapsed. A UID repeated inside one list: the first row keeps it,
  later rows lose it (matched by name) and a problem names both rows. Rows with a blank UID in a UID list are named in
  one note. OnePagerDoc gains `uid_column: str = ""` (the letter, "B", when read).
- Link keys: an item WITH a uid gets key = sha256("uid\x1f" + folded uid)[:16]; items without keep today's key.
  item_ident stays the 4-tuple (arity unchanged). A 2.1 record (5-wide rows) must restore byte-equal as today.
- Session record: rows are stored as read (6 wide for a UID list) and restore must yield a doc EQUAL to the exported
  one for a UID list with and without its header row. FORMAT → 2; the reader accepts 1 and 2; the Excel carrier goes
  through the same format check.

#### D2 — matching
- Both lists carry a UID column: items pair by UID whatever their swimlane, name or row. Items WITH a uid and no
  partner are NEW / REMOVED (never name-matched). Items without a uid (both sides) go through today's name rule among
  themselves. Exactly one list carries UIDs: today's name rule for everything + a note saying so.
- CompareRow gains, after `key`: `uid=""`, `prior_name=""` (set when a UID pair's names differ beyond
  case/spacing/twins), `prior_lane=""` (set when the swimlane keys differ; the row is drawn in the CURRENT swimlane).
  Matched rows carry the CURRENT name and lane. Date statuses are unchanged. LaneSummary gains `renamed`, `rehomed`.
  _collapse groups on uid too. The "spelling twin" note must not fire for a rename; the swimlane-move note states the
  move for a UID pair instead of REMOVED + NEW.

#### D3 — change log, and where variance is written
- `change_log(doc)` → one entry per row that is not plain unchanged: uid, swimlane, name, and sentences:
  `finish +48 cal d (3/28/28 to 5/15/28)`, `start −5 cal d (…)`, `moved +46 cal d (…)` for a milestone,
  `renamed (was “Old name”)`, `swimlane was “Old”`, `new`, `removed`. No arrow glyphs (not in the mono subset).
- The per-item delta run leaves the slide's labels (PlacedCompare.delta = "" for schedule rows; risks keep theirs).
  The ghost and move connector stay. Legend wording follows.
- CHANGE SUMMARY box per swimlane = the counts line + one line per change-log entry of that swimlane, largest
  |finish delta| first, e.g. `Boots 2: finish +48 cal d`, `CDR: moved +46 cal d`, `New name (was “Old”)`.
  Lines wrap at the box width (never cut); sizes 6.0 down to SUMMARY_MIN 3.2; when not every line fits at 3.2 the box
  shows the lines that fit and a last line `+N more in the change log` — never an ellipsis.
- Excel export: "Compared items" gains Unique ID, Prior name, Prior swimlane; a new "Change log" table follows it.
  Studio DATA drawer and the Polaris² compare page list the change log on screen.

#### D4 — labels
- Activity (start ≠ finish): `Name (m/d/yy – m/d/yy)`; milestone: `Name (m/d/yy)`. CURRENT dates; a REMOVED row
  shows its prior dates. Both slides (Timeline and Compare) use the rule.

#### D5 — swimlane names whole (invariant L1)
For every lane: the lines joined by spaces ARE the full name (no "…", nothing dropped); every line's painted width ≤
the gutter's text width; lines × name_pt × 1.2 ≤ the band's height. Ladder: (1) largest size 12 → 6.0 in 0.5 steps,
any number of lines; (2) widen the gutter (today 14–108) in steps up to 210 pt — chart and everything right of it
shift, painters read the layout's fields; (3) size down to 4.5; (4) give the lane blank rows so its band is tall
enough; (5) break a word that is longer than a line (no mark added). Lane names are set in a heavier face: a width
factor measured for that face (not 0.52). Painters hold each line to its cell exactly as a backstop.

#### D6 — page space (invariant P1: zero faults)
An INDEPENDENT oracle (tests only, not written by the layout's author): every text box inside the slide; no
text-on-text intersection; no label on a foreign glyph; lane names inside gutter and band; lanes above the legend.
Exempt by operator ruling (ADR-0543): logic-link shafts/heads/tags. Advisory, not a fault: the data-date line behind
a haloed label (labels prefer the side that does not cross it).
- Item/risk labels are never `clipped`: the slide's label size is capped so each label fits inside, right or left;
  if a label fits no side at 3.4 pt it wraps on word boundaries within the roomier side and takes the rows it needs.
- Capacity: rows that cannot be drawn at the emergency floor are NOT drawn; the layout names them (`left_off`), the
  subtitle counts them, the notices list them. Bands never pass the legend.
- Title steps down in size to fit one line; the subtitle wraps to two lines then steps down; the legend takes the
  rows it needs (zone grows upward, lanes shrink), its returned size is the size used; caption clears the legend.
- Proof: a seeded population (operator's template, long swimlane names, one-word names, dense lists, many lanes,
  renames, long file names) through the oracle on the model AND measured boxes in Chromium on LODESTAR's slide, with
  mutation twins (the 2-line cap restored; the label cap removed) red by name; poppler for the PDF.

#### D7 — close-out
LODESTAR 2.2.0, pyproject 1.0.300, ADR-0545, README / USER-GUIDE 12c / DESIGN-SYSTEM 7c / studio copy / COLUMNS_HELP
/ _RULES; pyz rebuilt; wheel + nine installers rebuilt LAST; state docs rotated; three digests re-derived on purpose.

#### Assumptions to attack (A1–A12) — see the attack workflow.

### AMENDMENTS after the QC-3 attack (these OVERRIDE the text above; full verdicts: recon/attack-A1.json, attack-A2.json, …)
- [A1 partly refuted] Blank the variance in `_label_for` (onepager_compare.py ~:753), not on PlacedCompare; risk rows
  keep their run and pptx.py ~:1353 must read `p.impact or p.delta` as pdf.py ~:1144 does. Legend labels, the two
  read-me literals (pptx.py ~:1490, pdf.py ~:1237 — they also say "col. D" where the slide says column E: fix the
  letter for both layouts) and the Polaris² explainer copy change; the test guard that asserts `.opc-delta` /
  `.lss-delta` texts is re-aimed at the CHANGE SUMMARY lines with a non-zero count assert.
- [A5 partly refuted] The painters carry no gutter literal, but ~28 layout sites use module constants: thread a
  per-layout chart-left / gutter edge through them and choose the gutter BEFORE packing (or in a re-pack loop), not
  after fit_rows. Width model for swimlane names and item labels: a per-glyph advance table for IBM Plex Sans 600 and
  400 (as pdf.py has for Helvetica) × ~1.002 — a single constant is only safe near 0.95 em for names.
- [A12 held] A wrapped item label needs a new `lines` field read by every painter.
- [A2 partly refuted] Rule (a) ALSO requires that header C is not a date word and no content row's column C reads as a
  date. Rule (b) is DROPPED: a header-less sheet whose legacy read fails on every row gets a sentence naming the
  remedy (add the header row / download the template).
- [A3 partly refuted] The alt-text (stripped deck) fallback: add the uid to the item alt text and write six cells, or
  keep that fallback five-wide — decide on purpose and pin the stripped-deck restore of a UID list with a test.
- [A4 partly refuted] A uid-keyed item must ALSO answer to its 2.1 name key in rebind. The xlsx format check lives in
  restore_export (not payload_from_sheets). README says a 2.1 program opens a 2.2 Excel export as an empty slide.
- [A11 REFUTED → D2 rewritten] (1) exact duplicate rows collapse first; (2) a UID repeated inside one list identifies
  NONE of its rows (all of them fall to the name rule; a problem names the rows); (3) after the UID pass EVERY
  leftover goes through today's name rule, except that two rows that BOTH carry a usable id never pair by name;
  (4) "the list carries UIDs" means at least one id was read; (5) the uid is folded like names (typographic twins,
  case, whitespace), digits-only ids drop leading zeros, float artefacts print in shortest form; (6) a notice when
  most UID pairs changed name (the column probably holds something else).
- [A7 REFUTED → D6 labels rewritten] No slide-wide label cap. Placement order per item: right of the shape, left of
  it, INSIDE the bar (any bar, matched/complete/thin included — verify the inside fit too), else a row of its own
  inside the chart directly under its shape (always fits: 113 chars at 3.4 pt = 200 pt < the chart). A label may carry
  wrapped `lines` (new field, read by every painter). `clipped` must never be set; delete the flag's last use.
- [A6 partly refuted → D5] Blank rows are zero-sum: grant one only while Σrows × 3.6 ≤ the lanes' height; otherwise
  the lane goes to capacity (name lines count as rows). Try 4.5 pt BEFORE widening the gutter to its cap.
- [A8 partly refuted → capacity] Capacity is ROWS (and legend rows are inside the sum). `left_off` is a sheet-order
  suffix, whole swimlanes included, found by a trial layout in ONE shared helper and passed through the window's
  (view, omitted) channel with its own reason; the subtitle counts it; names go to the notices AND into the exported
  deck's notes / the PDF's text; left-off rows always stay in the session record and in every table.
- [A10 partly refuted → summary box] A one-line form exists: counts and `+N in the change log` on the same line; a
  token longer than a line breaks. Box order: renames and swimlane moves FIRST, then by |finish delta|; a rename line
  is never among the lines dropped. The counts line keeps `worst slip`. The Change log table is the complete record.
- [critic 1d] ANY difference between a UID pair's two name cells is logged: `renamed (was “…”)`, or
  `respelled (was “…”)` when only case / spacing / dash-quote style differs.
- [critic 1f] The data-date line is painted OVER labels today. The layout returns `today_gaps` (y-spans where the line
  would cross a label); every painter breaks the line there; the oracle counts line-on-label as a FAULT.
- [critic 1h] D5 holds on every surface: web/onepager.py option_label (the link picker, used by both programs) never
  cuts the swimlane part. Widths come from committed per-glyph advance tables (Plex Sans 400/600; Helvetica(-Bold) for
  the PDF; the larger wins where one layout feeds several faces).
- [critic 3a] The PowerPoint alt-text record gains uid, prior_name, prior_lane; _payload_from_deck writes UID rows;
  the partial-restore sentence names what alt text cannot carry.
- [critic 3b] Proof covers ALL painters: LODESTAR's slide and both Polaris² pages measured in Chromium, the .pptx via
  LibreOffice → PDF → poppler boxes, the PDF via poppler. A <text> bbox is 1.25–1.45 em tall while line pitch is
  1.2/1.25 em: the oracle uses ink boxes (width measured, height = the em box), or it is red on the pristine slide for
  the wrong reason. New browser tests carry no skip branch; python playwright is installed before the gate.
- [critic 3c] FORMAT 2 is written only when a list carries uid_column, else 1; the wrong-format test moves to 3.
  D7 also covers web/i18n.py, LESSONS-LEARNED, NEXT-SESSION-PROMPT, and the stale "PowerPoint is unverified" copy
  (lodestar/README.md, lodestar_studio.py — the operator verified it 2026-10-02).
- [legend, title] The legend's returned size IS the size its positions used (bug at onepager.py ~:1497-1512,
  onepager_compare.py ~:1187-1202). The title (LODESTAR's default Compare title is built from two file names — 148
  chars measured, right edge x=1228) steps down and then wraps inside its zone; nothing is cut.
#### D8 — what the operator will see change (say it in the ADR and the PR)
Column letters one to the right for a UID list (legend "Complete (column F)", subtitle, upload option, tour); the red
variance run gone from labels, legend rewording; labels with two dates; swimlane column possibly wider; long lists
leaving rows off by name; the data-date line broken behind labels; a Change log table; renames shown as one item.
#### FLAGS for the operator (one constant each, cheap to reverse)
F1 variance run off the labels (LABEL_VARIANCE = False) · F2 a milestone shows one date (MILESTONE_BOTH_DATES =
False) · F3 the Timeline slide takes the two-date label too · F4 rows left off by name at capacity (vs refusing the
slide) · F5 logic-link shafts/heads/tags stay exempt from no-overlap pending confirmation (the oracle reports them).
