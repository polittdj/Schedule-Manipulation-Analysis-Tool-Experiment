# B11fix (session 7) — close B11's verifier findings V1, V2, V3 (sentences and tests)
Worktree: /tmp/claude-0/s/145695053445/scratchpad/build/wt/B11fix (detached at 9c7c25f4). Scratch: $B/scratch/B11fix/.
No predecessor notes existed at start (fresh run). Started 2026-12-04 21:11Z (date -u read).

## STATUS: IN PROGRESS — reading (verifier's notes read in full; builder's notes, contract G30/G48/G34/G35, STAGE-RULES next)

## Log (written as I go)
### 21:11Z — start
- import proof: `cd $WT; PYTHONPATH=$WT/src python -c "import schedule_forensics as s; print(s.__file__)"` ->
  /tmp/claude-0/s/145695053445/scratchpad/build/wt/B11fix/src/schedule_forensics/__init__.py (Python 3.13.18)
- `git status --short` in the worktree: clean at start. HEAD 9c7c25f4.

### 21:20Z — READ (in full): COMMON-S7, brief B11fix, $B/notes/B11-verify.md (V1-V10, the 19 survivors, the tests it names),
### $B/notes/B11.md, STAGE-RULES, CONTRACT G30 / G32 / G34 / G35 / G43 / G48 / G50 / G51, tests/lodestar/test_lodestar_schedule_words.py
### (2,015 lines), the helper (reports/onepager.py Words / words / size_notes / left_off_*), compare_onepager_docs whole,
### build_compare_layout.scene / .draw, build_layout.draw, the studio's models / drawers, lodestar_actions clear + refusals.
- my src == the verifier's copy (`diff -rq $B/scratch/B11-verify/wt/src $WT/src` -> rc 0: B10fix touched tests only). So its
  mutant table ($B/scratch/B11-verify/mut/muts.py, READ-ONLY) applies as written: all 19 anchors occur ONCE in my tree.
- the archive in my worktree is current at start (`build_lodestar.py --check` -> "is current (1,649,073 bytes)", sha256 792da008…).
- Scratch: $S=$B/scratch/B11fix ; $S/pristine = `git archive HEAD src tests tools lodestar pyproject.toml | tar -x` (9c7c25f4, a READ);
  $S/probe/lib.py (imports a tree's words test module as a library) ; $S/mut/run.py <label> <base root> <ids> (a COPY per mutant,
  ONE edit from the verifier's table or $S/mut/own.py, ONE pytest, a line in $S/mut/<label>/campaign.log).

### QC-3 — THE PLAN AND ITS PREMISES (each attacked before the first src edit; what fell is recorded below as it falls)
P1 V1's three sentences reproduce on the real server at 9c7c25f4 with a schedule pair of my own (a repeated name whose copy was
   renamed, under a window).                                                          -> probe $S/probe/v1v3.py on $S/pristine
P2 each of the 15 survivors (+ C05, C10) passes today's words file on my tree.        -> $S/mut/old/campaign.log
P3 V3's loose sentences are each SAID in a schedule-only session today (seen first).   -> $S/out/loose-pristine-prose.txt (DONE, below)
P4 switching them moves pins in files I do not own (schedule documents pinned to "List cleared", "Parsed rows").  -> grep (DONE, below)
P5 an Excel session keeps its bytes (page, state, six exports).                        -> the verifier's excel_probe / exdiff, old vs new
P6 nothing PARSES the sentences I change (deck fallback, record, page script).         -> grep + the gate

### P3 MEASURED (21:19Z): `cd $S/pristine; PYTHONPATH=$S/pristine/src python $S/probe/loose.py $S/pristine` -> 28 sessions, 982 surfaces;
### 157 distinct prose phrases with list / row / sheet / column / parsed / usable (JSON keys of the layout and the record apart).
### Each read by hand. CLASSIFIED:
 IN SCOPE (a sentence said of a schedule document alone; the function can know):
  "N row(s) run past the date window's edge" (V1 ii) · "… a matched task had in the prior list" (V1 iii; "Compared rows" and
  "each row's Unique ID" are the TABLE's own rows: kept) · "Parsed rows —" · "▦ DATA and the Excel list:" + Compare's "the
  compared rows of ▦ DATA and the Excel list —" · "(the list does not fit one page" (left_off_note, LEFT_OFF_REASON) ·
  "N rows left off (does not fit one slide)" (subtitle: page, state, pptx, pdf) · "Rows left off the slide — N" (the studio's
  notice title) · "with them N more row would be left off it" (legend_chips_note: the same family, the layouts know).
  NOT in the census (it never clears): "List cleared." / "Both lists cleared." (label, toast, "Undid: …").
 LEFT — NOT MY FILE (listed for stage D2 / F; held in the census by exact phrase so the exemption cannot outlive it):
  reports/pptx.py left_off_text "N rows are left off this slide … Every row is still in the data" (pptx notes, pdf annex) ·
  reports/pdf.py _ANNEX_HEAD "Rows left off the slide" · reports/onepager_links.py gone_reason "is no longer in the list" ·
  reports/session_payload.py "name an item not in the list" · web/onepager_common.py COMPARE_EXPLAINER[2] "new and removed rows
  are real scope changes" (LODESTAR's compare_explainer reuses Polaris²'s third text for a schedule pair).
 LEFT — STAGE C (a control or a card): "1 · The list", "1 · The two lists", "Clear list", "Choose the PRIOR / CURRENT list",
  "Load the example list", "Download the template", "What the Excel list holds", "the page never guesses which list is PRIOR",
  "Data grid — the parsed rows", "Data grid — the compared rows and the change log", "Export the rows to Excel", "Compare two
  lists" (nav), "its lists, title, dates" (restore card), "its lists, dates, logic links" (export card), the launch page's
  "LISTS ABOARD", "Every list you have loaded is parsed and waiting".
 KEPT, TRUE AS SAID: "in N rows across N swimlanes" (the slide's rows) · "the list slot" (the slot's name) · "a sheet of the Excel
  export" · "this workbook" (the export) · "an Excel list's Unique ID column" · the launch invitations · a task NAMED "Punch list"
  (TP4: a pattern on a bare "list" would hit a task's name — the patterns must be phrases).
 NOT A SENTENCE (the record: no change): the settings rows "list source / list sheet / list derived …", sheet names
  "List (restore)" / "Prior list (restore)" / "Schedule (restore)", the restore sheet's "Row" column.
 UNDECIDED -> ruled by me, said to the lead: the export footer "Prior: a · Current: b · N rows · moves in calendar days"
  (compare_pptx / compare_pdf, typed "plain: a table's own rows") — the comparison's rows, not a document's: LEFT, listed.

### P4 MEASURED: pins on schedule documents that the ruling moves (files not mine — each a DEVIATION to report, moved by name):
 tests/lodestar/test_lodestar_schedule_actions.py:921 "Both lists cleared", :926 "List cleared" (two schedules / a schedule cleared);
 tests/reports/test_onepager_schedule_tables.py: `_timeline_drawer(<schedule>)["Parsed rows"]` (the drawer's caption key), 5 sites.
