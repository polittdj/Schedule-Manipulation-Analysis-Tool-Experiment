# B11-verify (session 7) — independent adversarial verification of LODESTAR 2.5 sub-stage B11 (the WORDS)
Worktree under test (READ-ONLY to me): /tmp/claude-0/s/145695053445/scratchpad/build/wt/B11 (detached at 0fa9be0a + the builder's uncommitted diff).
Scratch: /tmp/claude-0/s/145695053445/scratchpad/build/scratch/B11-verify/
No predecessor notes existed at start (fresh run). Started 2026-12-04 19:57Z (date -u read).

## STATUS: DONE (21:04Z) — VERDICT PASS-WITH-ISSUES. The defects (V1-V10), the ADDENDUM's checklist, UNVERIFIED and the verdict are at the END
## of this file; everything between is the log, in the order it was run.

## Log (written as I go)

### 19:58Z — scratch copies, import proof, the file's pair
- `$S/wt` = tar copy of the builder's worktree (no .git / caches); `sha256sum -c $S/wt-all.sha256` (1,050 files of src tests tools
  lodestar pyproject, hashed IN the worktree) -> "COPY == WORKTREE". `$S/pristine` = `git archive 0fa9be0a | tar -x`.
  `$S/base` = pristine + the worktree's tests dir (diff -r: "base src == pristine src", "base tests == wt tests").
  `diff -r pristine wt`: exactly the 10 src files + tests/reports/test_onepager_schedule_shapes.py differ, + the new words test;
  tools/, lodestar/ (pyz sha256 fc1e758c…), pyproject.toml identical. Worktree HEAD 0fa9be0a, last edit 19:51:52Z (stable).
  Changed-file hashes at copy time: $S/wt-changed.sha256 (re-checked at the end: see "Worktree after").
- import proof: `cd $S/wt; PYTHONPATH=$S/wt/src python -c "import schedule_forensics as s; print(s.__file__)"` ->
  …/scratch/B11-verify/wt/src/schedule_forensics/__init__.py (Python 3.13.18); same for $S/pristine -> its own src.
- GREEN `cd $S/wt; PYTHONPATH=$S/wt/src python -u -m pytest tests/lodestar/test_lodestar_schedule_words.py -q -p no:cacheprovider -rfE`
  -> "92 passed in 21.87s" (logs/wt-words.log)
- RED   `cd $S/base; PYTHONPATH=$S/base/src … same file --tb=line` -> "36 failed, 56 passed in 20.49s" (logs/base-words.log)
  = the builder's figures. (classification of the 36 below, once the diff is read)
- Read IN FULL: tests/lodestar/test_lodestar_schedule_words.py (2,015 lines). Reader facts to attack: PDF text = `(...) Tj` only
  (no TJ arrays, no hex strings), lines joined per BT..ET, blocks joined by a space; zip members decoded as text, tags -> space,
  attributes title/aria-label/placeholder/alt/value/descr/name kept; PATTERNS has no "usable item", no bare "sheet(s)" beyond
  "the [prior|current|same] sheet / one sheet / both sheets", no "list" alone.

### by 20:09Z (date -u read at 20:09:14Z) — the builder's diff read IN FULL ($S/b11.diff, 1,982 lines) + the final source of compare_onepager_docs; scopes listed
- `python $S/probe/scopes.py $S/wt` (the builder's own _sheet_scopes, read-only) -> 96 scopes / 215 literals ($S/logs/scopes-wt.txt).
- GATE so far (scratch copy $S/wt, `$S/rp.sh <label> $S/wt <files>` = one pytest at a time, -rfEs):
  * tests/lodestar, the 17 non-browser files but the words file -> "2 failed, 697 passed in 175.60s" (logs/wt-lodestar.log): the two are
    test_lodestar_pyz.py::test_committed_pyz_is_byte_identical_to_a_fresh_build and ::test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim,
    naming the 10 changed members = REBUILD NEEDED (expected; the worktree carries the committed archive).
  * tests/web (16 one-pager / guard files) + tests/test_standing_rules.py -> "410 passed, 3 skipped in 45.71s" (logs/wt-web.log)
  * tests/reports WHOLE directory: running (logs/wt-reports.log).

### 20:09Z (date -u) — MY OWN PROBE (independent of the builder's census): $S/probe/lib.py + own_probe.py
A real LodestarServer on loopback, http.client; containers read with ElementTree (every text node AND every attribute value, runs
joined both ways) / zlib (Tj, ', ", TJ arrays, hex strings; raw non-text streams; strings outside streams). 63 sessions, 3,398 surfaces:
`cd $S/wt; PYTHONPATH=$S/wt/src python $S/probe/own_probe.py $S/wt $S/out/own-wt.json` -> "wrote … sessions 63 surfaces 3398" (14.7 s).
Sessions (fixtures OTHER than the builder's): T1 my hand-built MSPDI (9 file properties + project Name as sentinels; task 0 flagged; a
left-out task with a sentinel name; an UNFLAGGED task used as target) unmapped / refusals / mapped + 2 extras / links / window / empty
window / re-mapped to nothing; T2 the .mpp-derived golden/project2_5/Project5.mspdi.xml (145 tasks, lane = Name) -> 105 left off by
capacity, then + a window (63 left off by capacity AND 42 by the window); T3 restored through pptx / pdf / xlsx / the deck without its
record (+ refusals, + window); C1 my own pair (target undrawn / drawn, switches, window, empty window, swap); C2 "numbered apart" and
"rename majority" pairs; C3 the .mpp-derived pair Project2 -> Project5 (target 5; capacity; + window; milestones only); C4 the pair
restored through the four doors (+ swap, + CURRENT let go by the bound); M1-M5 mixed pairs; R1-R2 a risk register beside a schedule;
B1 the bound's let-go on the Timeline; F1 the form routes (scripting off) + /launch + /api/preview; X1 refused drops.
- THE BRIEF'S PATTERNS over every schedule-only session (analyze.py … brief): 0 hits outside "C1 own pair cleared" (= nothing loaded:
  the Excel invitation, rightly). So the stated claim HOLDS on sessions of my own making.
- BROAD patterns (any row / column / sheet / usable / parsed / skipped / workbook …), every distinct hit read by hand ($S/out/own-wt-broad.txt)
  and every distinct answer sentence read ($S/out/own-wt-sentences.txt, 204 sentences). False or sheet-worded sentences about a SCHEDULE found:
  F1 (ADDENDUM D2, second half — STILL THERE) pure schedule pair C1, page + /api/state + xlsx Notes:
     "“Review” (Lane D) appears 2 time(s) in the prior schedule and 2 in the current: 2 prior and 1 current row(s) matched by Unique ID, 1 new"
     — reports/onepager_compare.py:723, a branch of compare_onepager_docs (typed "answers through the helper") that never asks it.
  F2 schedule pair's DATA drawer caption: "Compared rows — … and each row's Unique ID with the name and swimlane a matched task had in
     the prior list; …" ("the prior list" of a prior SCHEDULE) — web/lodestar_studio.py::_compare_rows (typed HELPER).
  F3 loose "list"/"rows" left on purpose by the builder (its notes say so): "List cleared. Its 1 logic link(s) went with it." (label +
     toast, a schedule cleared), "Undid: List cleared", "1 · The list" / "1 · The two lists", "Clear list", "the page never guesses which
     list is PRIOR", "Parsed rows —" (a schedule's document is written, never parsed), "N row(s) run past the date window's edge",
     "▦ DATA and the Excel list", "N rows are left off this slide … Every row is still in the data", "(the list does not fit one page)".
  Pre-existing, NOT B11's (same on pristine, an Excel list's bytes too): "a activity in the prior …, an milestone in the current".
- ADDENDUM D4 (garbled mixed refusal): ABSENT — real server, PRIOR rebuilt from a deck / CURRENT let go by the bound, POST /api/target ->
  "The PRIOR schedule is not held: the slide was rebuilt from the shapes of a deck that had lost its record. The CURRENT schedule is not
  held: LODESTAR keeps at most 4 schedules in memory at a time, and this one was let go. Drop each one's file on its slot again to set a
  driving-slack target." (restored-from-record + let-go variant: see the D4 probe below.)

### 20:13Z (date -u) — gate batch 3, Law 1 on my sessions, the Excel side byte for byte, POLARIS²
- tests/reports WHOLE directory on $S/wt -> "2 failed, 2257 passed, 1 skipped in 467.25s" (logs/wt-reports.log): the two are
  test_pdf_export.py::test_pdfdetach_lists_the_attachment_and_saves_the_same_bytes and ::test_the_reader_agrees_with_pdfdetach_on_the_hand_built_variants
  (ENVIRONMENT: the same two on $S/pristine -> "2 failed in 0.61s"); the skip is test_onepager_date_runs.py:1795 (LODESTAR_PRISTINE_SRC unset).
  => ADDENDUM D1 (a B3 pin red on the tree): ABSENT — tests/reports/test_onepager_schedule_shapes.py is green; its one assertion was MOVED by the
  builder ("(5/3/27, row 3)" -> "(5/3/27, Unique ID 2)") in a file B11 does not own, and REPORTED as a deviation. The new words are G48's.
- LAW 1 / G35 / G49 on MY sessions: `python $S/probe/sentinel_scan.py $S/out/own-wt.json <11 sentinels> "Punch list"` -> "exports scanned: 148 …
  sentinel hits: 0", positive control (a drawn task's name) seen in 37 pptx / 37 pdf / 39 xlsx. The scan is of RAW bytes: every zip member, every
  inflated PDF stream, the file itself; utf-8, utf-16 le/be, hex and base64 forms; TJ-array joins. Sentinels: the file's Title, Subject, Author,
  Company, Manager, Category, Keywords, Comments, the project-level Name, a flagged task left OUT (no swimlane value), an UNFLAGGED task used as
  the driving-slack target. Also 0 on every page / answer (no surface names a left-out task yet: stage C's card will). The .mpp-derived fixtures:
  "Commercial Construction" (their Title AND task 0's name) and "project.xml" (project Name): 0 hits in their 12 exports (control seen in all 12).
- THE EXCEL SIDE, BYTE FOR BYTE (attack 3): $S/probe/excel_probe.py on $S/pristine and on $S/wt (38 Excel-only sessions, 189 surfaces: empty
  states, a list with bad / id-less / twin-id rows, links, window, empty window, risks, 70 lanes, the older layout, header-only, the example,
  a pair with renames / duplicates / ties / a moved lane / a repeated id, id-less pairs, ids vs none, a long pair, an empty pair, the six
  exports restored through their six doors, the form routes, the stopped page, /launch, the static script, the template), then
  `python $S/probe/exdiff.py out/excel-pristine.json out/excel-wt.json` -> "surfaces identical: 86; different: 103 … distinct changed segments: 31".
  * ALL 85 export surfaces (68 real pptx / pdf / xlsx + 17 refusals) and the stopped page: IDENTICAL bytes.
  * The 31 changed segments, each read ($S/out/excel-diff.txt): accept=".xlsx,.mpp,.xml" on lsFile / lsFilePrior / lsFileCurrent; the Timeline's
    and Compare's empty takeaway and line; the new <details> "What a schedule gives"; the tour's steps 1 and 2; the slot verbs ("Drop the Excel
    list, or a schedule (.mpp or .xml), here, or", "Replace the list — drop a workbook or a schedule here, or"); /launch's two heroes and two
    quick actions; the script's four toasts. NOTHING else: every sentence about a loaded Excel list keeps its bytes.
- POLARIS² (attack 4): $S/probe/polaris_probe.py — the real FastAPI app (TestClient), 52 surfaces: both pages empty / loaded / windowed / 70 lanes
  / header-only / a pair / swapped / an empty pair / an .xml and an .mpp upload (refused) + pptx / xlsx / docx exports + the two statics + the
  explainer object -> exdiff: "surfaces identical: 38; different: 14 … distinct changed segments: 1" = `<meta name=sf-launch content="…">`, a
  per-process token (two runs of the SAME pristine tree differ in it and in nothing else). `chrome._EXPLAINERS["One-Pager Compare"] is
  onepager_common.COMPARE_EXPLAINER` -> True on the B11 tree. tests/web/test_onepager_page.py + test_onepager_surface_uid.py are inside the
  "410 passed" batch above.

### 20:17Z (date -u) — THE MUTANT CAMPAIGN is running (background, ONE pytest at a time): 84 mutants of my own
Table: $S/mut/muts.py (id -> what, [(file, old, new)], extra test files); every anchor asserted to occur ONCE (`python $S/mut/run.py --check`
-> "anchors checked: 85 bad: 0"). Runner $S/mut/run.py: per mutant a root $S/mut/<id>/ = a COPY of the worktree copy's src and tests with ONE
edit (diff kept in $S/mut/<id>.diff), run there with PYTHONPATH=$S/mut/<id>/src: the words file + the extra files named; output $S/mut/<id>.out;
one line per mutant in $S/mut/campaign.log. Order: $S/mut/order.txt (the ADDENDUM's and the brief's first).
Families: A (52: one per sentence function / branch routed through the helper, bypassed) · B (6: the helper's own switch) · P (5: a false
sentence planted in ONE carrier: notes+annex, alt text, PDF page text, the record, slide text) · L (1: a left-out task's NAME into the document)
· D (10: the invitations, accept, POLARIS²'s objects) · C (10: the census's own eyes — its oracle narrowed, its readers blinded).
IF I AM KILLED HERE: `tail $S/mut/campaign.log` says how far it got; re-run the missing ids with `python $S/mut/run.py <ids>`.

### 20:24Z (date -u) — while the campaign runs: more probes of my own (all on $S/wt, the real server)
- STATIC, read-only IN the builder's worktree (no cache written): `ruff check . --no-cache` -> "All checks passed!"; `ruff format --check . --no-cache`
  -> "1605 files already formatted" (rc 0); `node --check` on every static .js -> rc 0. (mypy / bandit: after the campaign.)
- PYTHON 3.10.20 (uv's): each of the nine changed archive members compiles (`python3.10 -I -c compile(...)` x 9 -> "3.10 compiles …" x 9).
- ADDENDUM D4, second variant ($S/probe/d4_probe.py): PRIOR restored from its RECORD (pptx), CURRENT let go by the bound (5 drops, 4 undos:
  current v1.xml schedule None + digest kept; prior schedule None, no digest) -> POST /api/target answers "The PRIOR schedule is not held: the
  slide was restored from its record. The CURRENT schedule is not held: LODESTAR keeps at most 4 schedules in memory at a time, and this one
  was let go. Drop each one's file on its slot again to set a driving-slack target."; each slot's mapping refusal names its own reason; both
  slot lines end "· its file is needed again to change its fields." => D4 ABSENT in both variants. (B10's owed sentence: TRUE on the page.)
- THE OWED WORDS, on pages I rendered (attack 6): G51 "Unique ID 0 (the project summary task)" in the left-out sentence (page 116x, answers
  348x, xlsx 34x); "(no name)" 0x; the Title 0x anywhere. NOTE: lodestar_schedule.left_out_named has NO caller in src — no card lists left-out
  tasks by name yet (stage C), so the dash form the brief quotes ("Unique ID 0 — the project summary task") is rendered nowhere; T4 / T5
  (tests/reports/test_schedule_task0.py) are inside the green reports sweep. B5: a deck that lost its record -> 0x "Nothing is drawn yet", 0x
  "restored from its record"; "The fields this slide was drawn with are not known: they were in the record its deck lost. …" on the page and in
  the RE-EXPORTED workbook's Notes (14 xlsx hits). B4-verify: an unmapped schedule's pptx / pdf answer = "Nothing is drawn yet: choose the field
  that names each task's swimlane and the flag that marks the tasks to draw. There is no slide to export."; one slot: "the CURRENT slot is
  empty: Compare needs a PRIOR and a CURRENT — there is no slide". B6 / B3 / B2: slot line "Loaded Plan March.xml · a schedule · 10 item(s) by
  Unique ID · 2 at 100 % complete · 2 flagged tasks left out."; takeaway "… 0 at 100 % complete."; subtitle "… · 0 at 100 % complete · moves in
  calendar days". All TRUE as rendered.
- EDGE SCHEDULES ($S/probe/edge_probe.py; 15 sessions, 840 surfaces): task names that read as dates or status words ("Jan 2027", "3/15/2026",
  "2026-06-30", "Complete", "100%", "5/1/2026 - 6/1/2026", "Unique ID", "Task"), swimlanes that differ by spacing / case, twin tasks, a
  one-task schedule — live AND restored through pptx / pdf / xlsx / the deck without its record: brief patterns -> "distinct 0". The sheet
  reader's sentences are NOT produced for a schedule restored through the workbook door.
- OPERATOR TEXT NEVER BECOMES MARKUP in the new sentences ($S/probe/markup_probe.py: a file name '<img src=x onerror=alert(1)>&"q\'.xml', task
  and swimlane names with tags, Timeline + Compare, every region and both pages) -> "raw markup findings: 0".
- MIXED PAIRS (M1-M5 of my probe): ADDENDUM D3 ABSENT — PRIOR schedule / CURRENT Excel list says "2 marked complete in column F or at 100 %.",
  "Solid is the current list", "a check marks what the list's status column says is complete or the schedule holds at 100 %", subtitle
  "N complete (column F or 100 %)", legend "Complete" — nothing false of the Excel CURRENT list. Residual (note): a TIE between an id-less
  list and a schedule's twin tasks reads "List noids.xlsx row 2 and Twins.xml Unique IDs 30, 31 (…): 1 prior and 2 current row(s) carry this
  swimlane, name and date, and no Unique ID says which is which — … give each of these rows its own Unique ID in both lists and each is
  followed" (the schedule's tasks HAVE their own Unique IDs; "both lists").
- Shipped modules OUTSIDE the test's 11 SENTENCE_MODULES that carry sheet-stem literals ($S/probe/scopes_all.py): reports/onepager_links.py
  (gone_reason), onepager_risks.py (the register: a workbook), pdf.py (_ANNEX_HEAD), pptx_read.py, schedule_read.py ("N blank rows of the
  file were skipped." — MS Project's own blank rows: true), session_payload.py (a tampered record's refusals), xlsx*.py. The static guard does
  not read them; the hook watches them. None showed a brief-pattern word in any schedule session of mine.

### 20:56Z (date -u) — CAMPAIGN 1 DONE: 84 mutants -> 66 KILLED, 18 SURVIVED (1 of them EQUIVALENT, mine) — $S/mut/campaign.log, $S/mut/<id>.out / .diff
KILLED BY NAME (the function's own param of test_no_sentence_about_a_schedule_cites_a_sheet, or a typed test): A01 size_notes "5 failed" ·
A02 draw "5 failed" · A02b ONE left-off line keeps "row N" "4 failed" (…[reports.onepager.build_layout.draw] + the leaves-off test) · A03 the
sheet tab "Skipped rows" "9 failed" (…[reports.onepager.onepager_tableset]: the census READS sheet names now — session 6's K2 is closed) · A03b
"Source row" column "1 failed" (tests/reports/test_onepager_schedule_tables.py::test_a_schedules_tables_carry_no_row_column_…: B6's, not the
census) · A04 "8" · A05 "8" · A06 "9" · A06b "8" · A06d "8" · A06e the renames note "column B … a row number" "8 failed" (session 6's P is
closed) · A08 "10" · A09 "10" · A10 "8" · A11 "8" · A11b "8" · A12 "4" · A14b "4" · A15 "9" · A16 "9" · A17 "8" · A18 "10" · A20 "9" · A21 "8" ·
A21b "8" · A22 "9" · A22b "1" (the mixed-pair test) · A23 "8" (session 6's V) · A23b "1" · A24 "9" · A25 "8" · A26 "9" · A28 "8" · A29 "2" ·
A30 "2" · A30b "4" · A32 "9" · A33 "9" · B01 the switch inverted "35 failed" · B02 any-for-all "4 failed" (session 6's D3 cause: the mixed-pair
test + the helper's) · B03 "4" · B04 "12" · B05 "1" · B06 "1" · P01 notes + annex "3 failed" (…[reports.pptx.left_off_text]) · P02 alt text of
EVERY shape: every schedule test F (run stopped by me at 311 s: the hook is quadratic in its hits; re-run as P02b) · P03 PDF page text only
"1 failed" (the surface named: 'pdf stream 2', 'Rows 9') · P04 the record only "9 failed" · P05 slide text only "7 failed" · L01 a left-out
NAME into the document "13 failed": the words file's G35 test AND tests/reports/test_deck_fallback_schedule.py::test_no_carrier_holds_a_left_
out_name_an_undrawn_targets_name_a_files_property_or_a_digest[timeline] (B5's carrier census still SEES) + 11 of test_session_payload_schedule
· D01 accept widened on Restore "1 failed" · D01b accept Excel-only on CURRENT alone "1" · D02 POLARIS²'s drop zone accepts .mpp "2 failed"
(the words file's pin + tests/web/test_onepager_page.py::test_the_empty_page_explains_the_three_columns_and_offers_the_template) · D04 "1" ·
D05 POLARIS²'s EMPTY_SUB given the addition "1 failed" (ONLY the words file's typed pin; POLARIS²'s own three page files stay green) · D06 "1" ·
D07 "1" · D08 "1" · D09 POLARIS²'s COLUMNS_HELP given a schedule sentence "1 failed" (ONLY the words file's pin) · C02 oracle without "the sheet"
"1 failed" (the control) · C03 "3" · C04 "2" · C06 notes not read "3" · C07 no attribute read "1" · C08 PDF not inflated "5" · C09 sheets not read "7".
EQUIVALENT (my mistake): D03 — `tuple(COMPARE_EXPLAINER) is COMPARE_EXPLAINER` in CPython ("tuple(t) is t: True"); re-run as D03b with (*t,).
SURVIVORS (each "92 passed" unless said), with the REAL-ROUTE proof that it is not equivalent ($S/probe/demo.sh <id> … = my own probe run
against $S/mut/<id>/src and against the B11 tree; d4_probe.py / a14_demo.py where said):
 (a) words INSIDE the brief's own patterns that no census session reaches:
  A07 a crowded SCHEDULE PAIR (session 6's "I" — STILL unseen). Real route, Project2 -> Project5 (.mpp-derived, lane = Name): page + /api/state
      + xlsx Notes say "This comparison does not fit one slide even at the smallest size: the last 105 rows of the sheet are left off the slide
      … Split the lists into two one-pagers." (B11 tree: "the last 105 tasks … Flag fewer tasks, or split them between two one-pagers.")
  A34 _rows_of: a mixed pair's TIE cites the schedule's tasks by sheet rows — page: "List noids.xlsx row 2 and Twins.xml rows 2, 3 (Lane D ·
      Review …)" (B11 tree: "Twins.xml Unique IDs 30, 31"). The builder's notes say this branch is "reached by no test".
 (b) the two-reason refusal: A31 "149 passed" (words + test_lodestar_schedule / _schedule_actions / _bounds). Real route (d4_probe on mut/A31):
      "The PRIOR and CURRENT schedules are not held: the slide was restored from its record. …" although CURRENT was let go by the bound.
 (c) a sheet's VOCABULARY outside the nine pattern families (the helper's .list / .marked / .row, "usable item") — a call site that hard-codes
     it is invisible to the census, and the typed-HELPER guard is satisfied by ANY mention of the helper in the function:
  A13  an unmapped / nothing-drawn schedule's workbook (Logic links sheet): "The list has no usable item, so no logic link is drawn." (session
       6's L2 — STILL unseen)   · A13b "No item of the list falls inside the date window, so no logic link is drawn."
  A14  a schedule pair that draws nothing (a14_demo.py): "Neither list has a usable item, so no logic link is drawn."
  A06c "Unique ID 70 (Lane H · Punch list): marked complete in the prior list, not complete in the current" (page, /api/state, xlsx)
  A06f "If the two lists number the same tasks differently, the ids cannot be followed: correct them, or remove the column from both lists to
       match by swimlane and name." said of two schedules (a remedy that does not exist)
  A06g "4 rows share a swimlane and a name with a prior row but not a Unique ID …"   · A06h "appears 2 time(s) in the prior list and …"
  A08b "107 passed" the workbook's sheet tab "How each list was read" for two schedules   · A11c "Solid is the current list" (page, state)
  A17b the change log's caption "what changed between the prior list and the current one"   · A24b "Replace the list — drop a workbook …"
 (d) the census's own ORACLE is not pinned (edits of the TEST file): C01 the "no calendar" pattern deleted -> 92 passed; C05 the "skipped
     rows" pattern deleted -> 92 passed; C10 the exemption widened to Polaris²'s rules -> 92 passed. (Made visible by X01 / X05: below.)

### 21:04Z (date -u) — CAMPAIGN 2 (7 more), the rest of the GATE, 3.10, the browser, a real .mpp, the render — all DONE
- CAMPAIGN 2 ($S/mut/campaign2.log): P02b ONE shape's alt text "22 failed" (alt text IS read) · G01 a new function with a sheet word and no
  table entry "1 failed" (test_every_function_that_carries_a_sheet_word_is_typed: the guard holds) · G02 a HELPER-typed function that switches
  by hand on doc.derived "2 failed" · D03b the chrome explainer a real copy "2 failed" (the words file's pin AND tests/web/test_onepager_surface
  _uid.py::test_the_rules_no_longer_say_the_sheet_has_no_id_to_follow) · X05 (C05 + A22) "2 failed" · X05b (C05 + A21b) "1 failed" (typed title
  pins hold "Flagged tasks left out") · X01 (C01 + A11) "92 passed" = SURVIVOR: with the "no calendar" pattern gone from the oracle, two
  schedules told "Every move is in calendar days — a One-Pager list carries no calendar." (real page: demo.sh X01) pass every test: that
  sentence — one of the brief's own seven — is held by ONE regex that nothing pins.
  TOTAL: 91 mutants run · 72 killed · 19 survived = 1 equivalent (D03) + 15 shown NOT equivalent on the real route (A07 A13 A13b A14 A31 A34
  A06c A06f A06g A06h A08b A11c A17b A24b X01[=C01]) + 2 test-side survivors not made visible (C05: both doubles are killed by typed pins;
  C10: not doubled).
- STATIC on $S/wt: `PYTHONPATH=$S/wt/src python -m mypy src/ --cache-dir $S/mypy-cache` -> "Success: no issues found in 195 source files" (rc 0);
  `bandit -q -r src` -> rc 0 (451 nosec warnings, no finding). (ruff / format / node: above.)
- ARCHIVE, in MY copy $S/py310/repo (the worktree's is untouched): `PYTHONPATH=repo/src python repo/tools/lodestar/build_lodestar.py` -> "wrote
  lodestar/LODESTAR.pyz (1,649,073 bytes, 59 members)", --check "is current"; sha256 792da008af6d29d2… = the builder's kept rebuild
  ($B/scratch/B11/LODESTAR.rebuilt-in-B11.pyz): the build is deterministic. `LODESTAR_PYTHON310=<3.10> … pytest tests/lodestar/test_lodestar_pyz.py
  tests/lodestar/test_lodestar_py310.py` in that copy -> "46 passed in 21.27s". REBUILD NEEDED in the real tree (10 members), as the builder says.
- PYTHON 3.10.20 AT RUN TIME: `python3.10 -I -S $S/probe/own_probe310.py repo/lodestar/LODESTAR.pyz …` -> "python 3.10.20 imports …/LODESTAR.pyz/
  schedule_forensics/__init__.py … sessions 63 surfaces 3398"; compared with the 3.13 source run: "surfaces identical: 3398 different: 0".
- BROWSER (real Chromium, 0 skipped): tests/lodestar/test_lodestar_studio_browser.py + test_lodestar_frame_browser.py + test_lodestar_launch_browser.py
  -> "118 passed in 56.23s" (logs/wt-browser.log).
- THE BUILDER'S NUMBERS, re-measured with its own machinery ($S/probe/census_counts.py): B11 tree — schedule "sessions 28, surfaces 982, exports
  67, sheet words 0, functions charged 0, hook errors 0"; control "sessions 6, surfaces 189, sheet words 1479 {answer 479, page 458, api 416,
  pptx 41, pdf 38, xlsx 47}, functions charged 29"; inside vs bytes pptx 39 / 0, pdf 36 / 0, xlsx 47 / 0; TABLE 96 = 21 + 34 + 16 + 3 + 22. All as
  reported. Pristine src: "sheet words 7726 … functions charged 19" (the builder's return says "about 7,000 … 17": testimony a little low, no defect).
  The 36 reds on the pristine src: 21 BEHAVIOURAL (words found / a sentence missing), 15 by construction (a function that does not exist yet).
- A REAL .mpp PAIR through the Java bridge ($S/probe/mpp_probe.py; 00_REFERENCE_INTAKE/mpp/Jacked Up Schedule 1.mpp and … 2.mpp, the reference
  inputs): "Read Jacked Up Schedule 1.mpp: 16 tasks. …" (1.0 s), mapped, compared ("1 slipped, 0 pulled in, 1 unchanged, 4 new, 13 removed — … 0
  at 100 % complete."), target set, six exports, /quit: brief patterns "distinct 0"; the second file's Title ("Jacked up Schedule for Politte")
  and both files' Author: 0 hits on any surface; the stopped page: "LODESTAR has stopped. Everything it held was in memory and is gone. …".
- RENDER ($S/probe/render_pair.py, 1440x1000, Dark / Bright / High contrast / Console): a schedule pair UNMAPPED (the longest new takeaway and
  line) and MAPPED — pageOverflowX 0, mainOverflowX 0, no long text overflowing, in all eight; two screenshots LOOKED AT
  ($S/render/pair-unmapped-dark.png, pair-mapped-bright.png): the sentences read as written, nothing overlaps. Seen on the unmapped page: the
  takeaway asks the analyst to "choose the field …" and the page offers no control to choose one ("Choose the PRIOR list", "Download the
  template", "Layout: Detect the layout" stand under two schedules) — stage C's (ruling 15), disclosed by the builder.

### WORKTREE AFTER (21:04Z): `sha256sum -c $S/wt-changed.sha256` and `-c $S/wt-all.sha256` IN $B/wt/B11 -> both clean ("same hashes as at 19:58Z",
"ALL 1,050 FILES … unchanged"); git status = the same 11 M + 1 ?? (+ the two ignored caches it had); HEAD 0fa9be0a; pyz fc1e758c… (committed).
The MAIN tree: 0 status lines. I wrote only under $S and this notes file. ($S is 3.0 GB: 91 mutant roots; nothing deleted.)

## DEFECTS (mine, each with its executed evidence above)
V1 [gap] THREE sentences of a pure SCHEDULE pair still speak a sheet's nouns on the REAL server (the ADDENDUM's D2, its residue; "row N" itself
   is gone): (i) reports/onepager_compare.py:723 "“Review” (Lane D) appears 2 time(s) in the prior schedule and 2 in the current: 2 prior and 1
   current row(s) matched by Unique ID, 1 new" — page, /api/state, the workbook's Notes (my sessions: answer 108 / page 32 / xlsx 34); (ii)
   reports/onepager_compare.py:1721 (build_compare_layout.scene, typed "plain") "1 row(s) run past the date window's edge — …" (session 6's
   J2; page + state); (iii) web/lodestar_studio.py::_compare_rows "Compared rows — … and each row's Unique ID with the name and swimlane a
   matched task had in the prior list" (page + state). compare_onepager_docs and _compare_rows are typed "answers through the helper"; these
   branches never ask it. FIX: said_c.row / said_p.list at the three sites; test test_a_schedule_pair_never_counts_its_tasks_as_rows (a pair
   with a repeated name whose copy was renamed, under a window) asserting "task(s) matched by Unique ID", "task(s) run past" and "in the prior
   schedule" on page, state and xlsx.
V2 [gap] THE CENSUS DOES NOT HOLD WHAT IT CLAIMS: 15 mutants survive and are not equivalent. Inside the brief's OWN patterns: A07 (a crowded
   schedule pair: "the last 105 rows of the sheet … Split the lists" — session 6's I, still unseen: no pair session leaves tasks off), A34 (a
   mixed pair's tie: "Twins.xml rows 2, 3"), X01 ("a One-Pager list carries no calendar" once the unpinned oracle loses one regex). Outside
   them: A31 (two reasons said as one), and the vocabulary the helper exists for — "the prior list", "marked complete", "rows share", "usable
   item", "How each list was read", "Solid is the current list" (A06c/f/g/h, A08b, A11c, A13, A13b, A14, A17b, A24b): a HELPER-typed function
   passes the guard with one mention of the helper, so a hard-coded branch beside it is invisible (which is how V1 stands in the tree).
   FIX (tests by name): test_a_schedule_pair_that_leaves_tasks_off_speaks_of_tasks (census session "compare capacity");
   test_a_tie_in_a_mixed_pair_names_the_schedules_tasks_by_unique_id; test_two_schedules_not_held_for_different_reasons_are_each_told_their_own;
   test_no_surface_of_a_schedule_session_calls_it_a_list (a second typed oracle over the schedule-only sessions: the prior|current list,
   marked complete, usable item, row(s), rows share, How each list, both lists); test_the_oracle_is_the_nine_typed_patterns (the names typed
   AND one typed example sentence per pattern that must match).
V3 [note] Loose "list" / "rows" the builder LEFT and disclosed (lead / stage C / F to rule): "List cleared. Its 1 logic link(s) went with it."
   (label + toast after a SCHEDULE is cleared), "1 · The list" / "1 · The two lists", "Clear list", "the page never guesses which list is
   PRIOR", "Parsed rows —" (DATA drawer; 16 pages), "… ▦ DATA and the Excel list:" (window notice; 73 pages), "(the list does not fit one
   page; …)" (xlsx Notes), "N rows are left off this slide … Every row is still in the data" (pptx notes, PDF annex).
V4 [note] A mixed pair's TIE reads the schedule's side as rows of a list: "… 1 prior and 2 current row(s) carry this swimlane, name and date,
   and no Unique ID says which is which — … give each of these rows its own Unique ID in both lists" (the schedule's tasks have their ids).
V5 [note] DEVIATION, disclosed and right: one assertion moved in tests/reports/test_onepager_schedule_shapes.py (B3's file).
V6 [note] G51's dash form ("Unique ID 0 — the project summary task") is rendered NOWHERE: left_out_named has no caller (stage C's card). What
   the page prints is "Unique ID 0 (the project summary task)"; "(no name)" and the Title are on no surface.
V7 [note] POLARIS²'s own page tests do not pin EMPTY_SENTENCES / EMPTY_SUB / COLUMNS_HELP by their bytes (D05, D09; the builder's M2): the words
   file's typed pins are the only guard of those three.
V8 [note] The hook is quadratic in its hits: with a word in every shape's alt text the file ran > 5 min (P02, stopped by me). A red census can be slow.
V9 [note] Pre-existing, an Excel list's bytes too: "a activity in the prior …, an milestone in the current" (compare_onepager_docs' milestone note).
V10 [note] Pre-existing (B5's F3): the restore toast names a pair's sources current-first through the JSON doors and prior-first through the workbook.

## THE ADDENDUM's CHECKLIST (session A172's rejected build), each shown by execution on THIS build
D1 a B3 pin red — ABSENT (tests/reports whole: only the two pdfdetach reds; the pin was moved by name and reported).
D2 "row N" of a schedule pair on the real server — "row N" ABSENT (0 hits of [Rr]ows? \d over my 71 schedule-only sessions, the static Excel help apart; the sentence now reads
   "Unique ID 21 (Lane C · Inspect) and prior Unique ID 20 share a swimlane and a name …"); its second sentence "… current row(s) matched by
   Unique ID" is STILL THERE = V1.
D3 false sentences about an Excel CURRENT beside a schedule PRIOR — ABSENT (M2: "2 marked complete in column F or at 100 %.", "Solid is the
   current list", "… the list's status column says is complete or the schedule holds at 100 %").
D4 the garbled mixed refusal — ABSENT, both variants (above); its branch is pinned by NO test (A31) = V2.
D5 the five unseen sentences — I: STILL unseen (A07); P: seen (A06e killed); K2: seen (A03 killed, sheet names are read); L2: STILL unseen
   (A13); J2: never switched in this build (typed "plain") and still said of a schedule pair = V1 (ii).

## UNVERIFIED (said, not hidden)
- The WHOLE suite (COMMON forbids it): I ran tests/lodestar (all but the two browser files below), tests/reports (whole), 16 tests/web files +
  test_standing_rules, three LODESTAR browser files. NOT run: test_lodestar_page_space_browser.py, test_lodestar_glyph_table_browser.py,
  tests/web/*_browser.py, the rest of tests/.
- Python 3.11 (CI's other interpreter): none here. The words file's hook uses code.co_qualname (3.11+): it runs on 3.13; 3.10 only runs the archive.
- A tampered record's refusals (session_payload) and B10's cap refusals: not exercised. The left-out names card and the field pickers: stage C.
- Real PowerPoint / Excel / Acrobat opening the six exports: not possible here (the pptx LibreOffice interop test is inside the reports sweep).
- Whether "flagged tasks", "Flag fewer tasks" read right to the operator: wording, not checkable.
- C05 and C10 (oracle / exemption edits): survived, NOT shown non-equivalent.

## VERDICT: PASS-WITH-ISSUES
The stage's three claims HOLD on everything I could make it show or export: (1) none of the brief's seven sheet-citations in any of 71 schedule-only
sessions of my own (51 + 15 edge + 5 of a real .mpp; 12 more are mixed pairs, a risk register or the form routes) (hand-built, .mpp-derived, a real .mpp, edge names; live, windowed, over capacity, restored through pptx / pdf / xlsx and the
deck without its record, let go by the bound) nor in the builder's 28; (2) an Excel list's sentences and all 68 exports keep their BYTES (189
surfaces diffed: only the 31 intended invitation segments differ), POLARIS²'s pages too (52 surfaces: only a per-process token differs);
(3) LODESTAR invites .mpp / .xml, POLARIS² stays Excel-only, the explainer is the very object. Law 1: 0 sentinel hits in 148 exports.
Gate green but the two pdfdetach environment reds and the two REBUILD-NEEDED lockstep reds. No blocking defect. Two GAPS (V1, V2) for the
lead to schedule before stage E; eight notes.

## STATUS: DONE. Return sent after this line.
