# B11-verify — independent adversarial verification of LODESTAR 2.5.0 sub-stage B11 (the WORDS)
Worktree under test: /tmp/claude-0/s/860729141718/scratchpad/wt/B11 (detached 1b59ed73; READ-ONLY to me).
Scratch: /tmp/claude-0/s/860729141718/scratchpad/build/B11-verify/
Builder's notes (TESTIMONY): build/B11.md. Brief: docs/STATE/lodestar-2.4-build/wip/notes/session5/briefs/B11.md;
plan section "B11" (plan/STAGE-B-PLAN.md :449-478). Started 2026-12-04 ~18:3xZ.
Scope note: the task template also names B7b items (bridge mutants, planted-java probe, #746 twins). B7b is NOT in this
worktree (git status: no mpp_bridge.py change) and has its own verifier (build/B7b-verify.md) -> those items N/A here.

## Log (written as I go)

## Check 1 — only owned files changed; baseline == 1b59ed73's src
- `git archive 1b59ed73 src tests tools/lodestar lodestar pyproject.toml | tar -x -C B11-verify/base1b59`;
  `diff -r -q -x __pycache__ build/B11/before/src B11-verify/base1b59/src` -> "BASELINE IDENTICAL"
- `cd wt/B11 && git status --short --ignored` -> 10 M (reports/onepager.py, reports/onepager_compare.py,
  web/lodestar_actions.py, lodestar_launch.py, lodestar_schedule.py, lodestar_studio.py, onepager.py, onepager_actions.py,
  onepager_compare.py, static/lodestar_studio.js) + ?? tests/lodestar/test_lodestar_schedule_words.py; ignored: caches only.
  `git diff --quiet -- lodestar/LODESTAR.pyz` -> unchanged. `find docs -name '*.py'` -> none (wt and main tree).
- Scope of the diff (read hunk by hunk): words; the `derived` plumbing for them (build_layout(derived=), size_notes(*derived),
  option_label(uid=, derived=), _link_uids); accept attributes (brief task 8); one new <details> (task 7); exports' refusal
  strings. No layout geometry, record field, route or number changed. The layout cache key (web/onepager.py:209) holds the
  whole doc (its `derived` included), so the new kwarg cannot share a cached layout across kinds.
  Table title "Skipped rows" -> "Flagged tasks left out" for a schedule changes the Excel export's SHEET NAME (reports/xlsx.py
  _sheet_names: a table title is only ever a sheet tab name) — see check 3, mutant K.
  -> CHECK 1 PASS (ownership + baseline).

## Check 2 — new tests green on wt (PYTHONPATH proven), red BY NAME on baseline
- import proof: `cd wt/B11 && PYTHONPATH=wt/B11/src python -c "import schedule_forensics..."` -> wt/B11/src/schedule_forensics/__init__.py
  (sheet_or_schedule present); baseline tree B11-verify/trees/base = base1b59/src + wt's tests (diff -r: identical) -> its src
  (no sheet_or_schedule).
- GREEN: `cd wt/B11 && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=wt/B11/src python -u -m pytest tests/lodestar/test_lodestar_schedule_words.py -q -p no:cacheprovider -rfE`
  -> "96 passed in 54.14s" (B11-verify/wt-words.log)
- RED: same file in trees/base, PYTHONPATH=trees/base/src -> "42 failed, 54 passed in 55.87s" (B11-verify/base-words.log)
  (builder's return said "39 failed / 53 passed": that was an earlier 92-test version of the file; final file = 96 tests.)
  Classified (base-specific.log, base-surfaces.log, probe/census-base.out):
  BEHAVIOURAL (24): no_surface[/api/state, studio page, PowerPoint, PDF, Excel] (words found, e.g. 'No list loaded', 'column B',
   'row N', 'status column', 'no calendar', 'of usable rows', 'one-pager list first'); no_sentence[13 fns: draw, size_notes,
   windowed_doc, compare_onepager_docs, compare_subtitle, _slot_info, compare_model, timeline_model, option_label, uid_card,
   empty_head, matching_notice, slide_sentences]; nothing_mapped (takeaway 'No list loaded — drop an Excel list…');
   leaves_rows_off ('the last 81 rows of the sheet'); bound_let_go (let-go doc told 'restored from its record');
   accepts_mpp (lsFile '.xlsx'); invite_a_schedule (takeaway); typed_here (7 untyped composers on base, e.g. _compare_extras,
   onepager_pdf/pptx).
  STRUCTURAL (18, red by construction, not behavioural evidence): 17 x a_function_typed_as_answering_through_the_helper_calls_it
   (AST: no helper call on base) + mutation_a_function_that_bypasses_the_helper (AttributeError: no sheet_or_schedule on base).
  NEVER RED on base (cannot have proven they see their fix): no_surface[toasts], [session log], [stopped page];
   no_sentence[onepager_tableset], [onepager_workbook], [build_compare_layout.<locals>.scene] (+ new fns _rule_paras,
   _no_pair, _no_slide which do not exist on base). -> see check 3 (mutants K, L, J).
- Census counts (probe/census-dump.py, the builder's own machinery): base: per session e.g. capacity api 569 / PPTX 81 / PDF 81 /
  Excel 82; wt: 0 hits in all 14 schedule sessions; Excel control on wt still finds words (compare example api 35, PPTX 3, PDF 4).
  -> CHECK 2 PASS (green; reds by name, behavioural where it matters), with the never-red list carried to check 3.

## DEFECT D1 (reproduced) — an existing pin goes RED on the worktree; the builder reported "No pin moved"
- `cd wt/B11 && PYTHONPATH=wt/B11/src python -u -m pytest tests/reports/test_onepager_schedule_shapes.py -q -p no:cacheprovider`
  -> "1 failed, 7 passed": test_it_is_in_the_window_and_in_the_order_its_finish_gives_it (line 271):
  ['Lane · Out by finish (5/3/27, Unique ID 2)'] != ['Lane · Out by finish (5/3/27, row 3)'] (its _doc is derived="schedule").
- same file on trees/base (1b59ed73 src): "8 passed". So B11's windowed_doc change turned B3's pin red. The new words are
  the CONTRACT's (G48), so the pin must MOVE BY NAME — but the file is B3's (not in B11's owned list) and not in the
  builder's gate; it was neither moved nor reported. (wt-shapes.log / base-shapes.log)

## Check 4 — my OWN probe (independent of the builder's census): the REAL server over loopback HTTP
- Probe: B11-verify/probe/own_probe.py — starts lodestar.server.serve(0) in-process, drives it with http.client
  (Host/Origin/Sec-Fetch-Site as a browser), uploads MSPDI schedules through /onepager[-compare]/upload (B8's sniff and
  intake), maps/targets/windows through POST /api/<action>, then GETs the page, /api/state and all exports
  (/export/{pptx,pdf,xlsx}/...). Reads INSIDE containers: every XML text node, paragraphs joined, AND EVERY ATTRIBUTE VALUE
  (sheet names included — the builder's census reads none but descr/title); PDF streams inflated, TJ arrays joined.
  Broad patterns (any "row(s)", "column", "sheet", "status column", "no calendar", "usable", "list first", "cell",
  "marked complete", "current schedule/list", "100 % complete"), every hit printed with context and reviewed by hand.
  Sessions: S1 TP4 v1/v2 pair + target + switches; S1b + a date window; S2 MY crafted schedule pair (same lane+name with a
  new Unique ID; a repeated name with one copy renamed; three renames; a 100 %-complete task removed; a task made a
  milestone; completion lost); S2b + window; S3 crowded pair (140 lanes); X1 the Excel example pair (CONTROL);
  M1 mixed PRIOR Excel/CURRENT schedule; M2 mixed PRIOR schedule/CURRENT Excel; T1 timeline + a link; T1b re-mapped to a
  flag no task sets; T2 crowded timeline. Run on wt (probe/own-wt.json) and on the baseline (probe/own-base.json).
  `cd B11-verify/probe && PYTHONPATH=wt/B11/src python own_probe.py wt/B11 own-wt.json` -> "wrote ... sessions 11"
- CONTROL X1 (Excel pair) on wt: finds 'column F', 'status column', 'no calendar', 'row N' (pickers) — byte-identical to
  base in the compared sentences (subtitle "2 complete (column F)", "2 marked complete in column F.", sub "status column").
- FIXED by B11 (base -> wt), seen on the real pages/exports: S1/S1b/S3 "N complete (status column)" -> "N at 100 % complete";
  "a One-Pager list carries no calendar" gone; "1 row(s) skipped" -> "1 flagged task left out"; "4 row(s) run past the
  date window's edge" -> "4 task(s) …" (S1b); S3/T2 "the last 101/81 rows of the sheet" -> "flagged tasks"; T1b workbook's
  link note "Nothing is drawn yet, so no logic link is drawn.".

## DEFECT D2 (reproduced; refutes the builder's "never reached by a schedule pair") — "row N" / "row(s)" of a schedule
- Pure SCHEDULE pair S2 (both slots MSPDI schedules, both mapped), wt page + /api/state + Excel export say:
  "row 6 (Lane C · Inspect, Unique ID 21) and prior row 6 (Unique ID 20) share a swimlane and a name but not a Unique ID —
  two tasks: one new, one removed, never matched by name"  and
  "“Review” (Lane D) appears 2 time(s) in the prior list and 2 in the current: 2 prior and 1 current row(s) matched by
  Unique ID, 1 new". Identical on base: B11 did not fix them. Composed in reports/onepager_compare.py::
  compare_onepager_docs (the `apart` notes ~:719-740 and the repeated-name note ~:665-669) — a function the census types
  as "answers through the words helper", so its by-function guard passes while two branches still say "row N" (G48).
  Reach: a task deleted and re-added in MS Project gets a new Unique ID under the same lane and name; any repeated
  task name whose copy was renamed. The census's only pair with per-task notes ("changes") meets neither.
## DEFECT D3 (reproduced; introduced by B11) — false sentences about an Excel CURRENT list in a mixed pair
- M2 (PRIOR schedule, CURRENT example-current.xlsx, a reachable LODESTAR state): base said (true of the Excel current)
  "2 complete (column F)", "2 marked complete in column F.", "a check marks what the status column says is complete",
  "Solid is the current list"; wt says "2 at 100 % complete" (subtitle on page/PPTX/PDF and takeaway — the 2 are column
  F's status words), "a check marks what the file stores as 100 % complete" and "Solid is the current schedule" — the
  current is an Excel list. Cause: sheet_or_schedule(..., *kinds) picks the schedule words when EITHER side is a
  schedule, for sentences about the CURRENT side only (web/onepager_compare.py slide_sentences `done`, `unit`, `check`;
  reports/onepager_compare.py compare_subtitle). The brief's task 3: "An Excel list's sentences keep their BYTES".
  (M1, PRIOR Excel/CURRENT schedule: wt's words true; its legend "check = complete (column F)" is false of the current
  schedule on base AND wt — pre-existing residual, not B11's regression.)
## DEFECT D4 (reproduced; introduced by B11; minor) — the mixed restored/let-go refusal is garbled
- probe/mixed_not_held.py (in-process, lodestar_actions.perform as the server's /api/target calls it): PRIOR restored
  from a deck (no digest), CURRENT let go by the four-schedule bound (5 drops + 4 undos) -> target refusal:
  "The PRIOR and CURRENT schedules are not held: the PRIOR's the slide was restored from its record; the CURRENT's
  LODESTAR holds at most four schedules at once and let it go. Drop each one's file on its slot again …"
  ("the PRIOR's the slide was …", "the CURRENT's LODESTAR holds …": ungrammatical). Source: web/lodestar_actions.py
  _not_held's mixed branch. No test reaches it.

## Check 6 — whole-tree gate in the worktree (and Python 3.10)
- `cd wt/B11 && ruff check . --no-cache` -> "All checks passed!" (exit 0)
- `ruff format --check . --no-cache` -> "1570 files already formatted" (exit 0)
- `bandit -q -r src` -> exit 0 (nosec warnings only)
- `PYTHONPATH=wt/B11/src python -m mypy src/ --cache-dir B11-verify/mypy-cache` -> "Success: no issues found in 195 source files"
- Python 3.10.20 (uv's): every changed archive member compiles (`python3.10 -I -c "compile(...)"` x 9 files) -> all OK.
- git status after all of it: unchanged (10 M + the new test file).

## Sweep — tests/reports WHOLE directory on the worktree (to find unreported reds)
- `cd wt/B11 && PYTHONPATH=wt/B11/src python -u -m pytest tests/reports -q -p no:cacheprovider -rfE --tb=line`
  -> "3 failed, 2256 passed, 1 skipped in 563.14s" (B11-verify/wt-reports-sweep.log):
  1. test_onepager_schedule_shapes.py::test_it_is_in_the_window_and_in_the_order_its_finish_gives_it = D1 (B11's).
  2-3. test_pdf_export.py::test_pdfdetach_lists_the_attachment_and_saves_the_same_bytes / ::test_the_reader_agrees_with_
     pdfdetach_on_the_hand_built_variants = ENVIRONMENT (this image's pdfdetach refuses -saveall and quotes names); the same
     2 fail on trees/base ("2 failed, 40 passed", base-pdf-export.log) -> pre-existing, not B11's.

## Check 3 — the WIDE campaign: 19 mutants of my own (scratch copies B11-verify/mut/<id>/src = wt src + ONE edit;
## defs in mut/defs/<id>.old/.new; diffs mut/<id>.diff; runner mut/run_mutants.sh runs the census file from mut/root
## (wt's tests copy) with PYTHONPATH=mut/<id>/src; outputs mut/<id>.out; log mut/campaign1.log)
Mutant list (each reverts ONE of B11's fixes, or swaps a load-bearing wording):
 G  draw's left-off line keeps "row N" for a schedule            (row N said of a schedule)
 X  _ids_card -> uid_card ("Unique IDs in column B")            (column B said of a schedule)
 Y  _slot_info keeps "no status column"                          (status column said of a schedule)
 S1 lodestar_schedule._why_not_held always "restored"            (restored-vs-let-go)
 S2 lodestar_actions._not_held never says let-go                 (restored-vs-let-go)
 S3 lodestar_actions._not_held inverted (let-go<->restored)      (restored-vs-let-go)
 K  onepager_tableset keeps "Skipped rows" (an Excel sheet tab)   (census must see every sentence)
 L  onepager_workbook keeps _NO_ITEMS ("no usable item")         (")
 J  compare window cut keeps "row(s)"                            (")
 I  compare size_notes without derived ("rows of the sheet")    (")
 P  renames note keeps "column B holds … a row number moves"     (")
 M  compare `here` keeps "row N"                                 (")
 N  milestone note keeps "prior sheet"                           (")
 T  matching_notice info branch keeps "column B"                 (")
 U  compare sub keeps "status column says is complete"          (")
 V  _rule_paras keeps Polaris²'s rules ("Column F", "no calendar") (")
 W  timeline_model keeps "No list loaded" over an unmapped schedule (")
 Z  _link_uids hands option_label derived "" ("— row N")         (")
 R  the studio shows Polaris²'s COMPARE_EXPLAINER                 (")
- Python 3.10 RUNTIME (beyond compile): scratch archive from a COPY of the wt (B11-verify/py310/repo, its own builder):
  "wrote lodestar/LODESTAR.pyz (1,624,615 bytes, 59 members)" (= the builder's figure; the wt's pyz untouched).
  `python3.10 -I -S probe/own_probe310.py py310/repo/lodestar/LODESTAR.pyz own-py310.json` -> "python 3.10.20 imports
  …/LODESTAR.pyz/schedule_forensics/__init__.py … sessions 11"; every session x surface hit-set IDENTICAL to the 3.13 src
  run (66/66): D2 and D3 reproduce in the archive under 3.10 too.
- S1 SURVIVES the census (96 passed) — and is PROVEN EQUIVALENT at program level: probe/s1_reach.py patches
  lodestar_schedule._why_not_held to RAISE and drives mapping/target/slack/clear on restored and let-go documents
  (timeline + compare, incl. the mixed restored/let-go pair) through lodestar_actions.perform -> "_why_not_held called: 0"
  (lodestar_actions pre-checks every path: _mapping, _pair_refusal). B11's let-go words in lodestar_schedule are
  unreachable defensive text (no test pins them; tests/lodestar/test_lodestar_schedule.py:846-866 asserts only the type).
- Extra mutant E (the brief's own list: "POLARIS²'s EMPTY_SENTENCES given the addition"): web/onepager.py EMPTY_SENTENCES[0]
  gets ".mpp or .xml" — run on the census file AND tests/web/test_onepager_page.py (below).
- Testimony re-count (census machinery, final file, base): api 1112 / page 1112 / PPTX 90 / PDF 90 / Excel 106, 18 functions
  charged (builder: 1,104 / 88 / 88 / 106, 16 — an earlier pattern set; not a defect). wt Excel control: PPTX 6, PDF 8,
  Excel 2 (= builder's), 10 distinct functions (builder: 11).
- B7b items of the template (bridge mutants, planted-java lookup under 3.10, #746 twins): N/A to this worktree (no
  mpp_bridge.py change here); B7b has its own worktree and verifier (build/B7b-verify.md).
### Campaign results (`mut/run_mutants.sh tests/lodestar/test_lodestar_schedule_words.py -- <ids>`; mut/campaign1.log, campaign2.log)
 KILLED BEHAVIOURALLY, by name:
  G  "8 failed": no_sentence[build_layout.<locals>.draw] + surfaces api/page/PPTX/PDF/Excel + leaves_rows_off test
  X  "5 failed": no_sentence[onepager_common:uid_card] (the composer) + surfaces + nothing_mapped + in-memory mutation test
  Y  "4 failed": no_sentence[lodestar_studio:_slot_info] + surfaces + nothing_mapped
  S2 "1 failed": test_a_schedule_the_bound_let_go_is_never_said_to_be_restored_from_its_record
  S3 "1 failed": same test (inverted wording)
  M  "4 failed": no_sentence[compare_onepager_docs] + surfaces api/page/Excel
  N  "4 failed": no_sentence[compare_onepager_docs] + surfaces api/page/Excel
  T  "4 failed": no_sentence[matching_notice] (+ uid_card over-charged: same token "column B", composed and discarded by it)
  U  "3 failed": no_sentence[slide_sentences] + surfaces
  V  "5 failed": no_sentence[_rule_paras] + surfaces (+ AST guard)
  W  "4 failed": no_sentence[timeline_model] + surfaces + nothing_mapped
  Z  "3 failed": no_sentence[option_label] + surfaces
  R  "3 failed": surfaces + test_every_function_that_says_a_sheet_word_is_typed_here (names _compare_extras)
  E  "1 failed": test_lodestars_empty_state_and_help_invite_a_schedule_and_polaris_stays_excel_only.
     (Brief premise FELL: POLARIS²'s own tests/web/test_onepager_page.py stays GREEN under E — "10 passed" — its pin is the
     substring "No list loaded"; only B11's new test guards it.)
 EQUIVALENT: S1 "96 passed" — unreachable through any action (probe/s1_reach.py: 0 calls), see above.
 SURVIVORS = DEFECT D5 (the census does not see every sentence a schedule document produces):
  I  "96 passed": compare capacity note -> "the last 101 rows of the sheet are left off the slide" on the page//api/state
     of a crowded SCHEDULE pair (shown by probe/grep_sessions.py on mut/I/src, session S3).
  P  "96 passed": renames note -> "column B holds something that does not stay with its task (a row number moves when a
     row is inserted)" on the page of a schedule pair with 2 of 3 tasks renamed (grep_sessions.py on mut/P/src, S4).
  K2 "96 passed" (keeps the helper call, schedule arm = "Skipped rows"): the Excel export's sheet tab "Skipped rows" for a
     mapped schedule timeline (grep_sessions T1 on mut/K/src); the census reads no sheet names at all.
  L2 "96 passed": the workbook's link note "The list has no usable item, so no logic link is drawn." for a schedule
     timeline with a link whose re-mapping draws nothing (grep_sessions T1b on mut/L/src).
  J2 "96 passed": "4 row(s) run past the date window's edge" on the page//api/state of a windowed schedule pair
     (grep_sessions S1b on mut/J/src).
  K, L, J (the same sentences, helper call REMOVED) were red ONLY by the AST guard
  test_a_function_typed_as_answering_through_the_helper_calls_it[...] — a structural check one helper call satisfies,
  which is also why D2's two un-switched branches of compare_onepager_docs pass it.

## Check 5 — the tripwire, and the pins the brief names (worktree, one pytest at a time; B11-verify/run_wt_pins.sh)
- `pytest tests/reports/test_record_2_2.py` -> "22 passed in 2.80s"  (TRIPWIRE GREEN)
- POLARIS² pins: tests/web/test_onepager_page.py + test_onepager_surface_uid.py + test_onepager_compare_page.py +
  test_onepager_matching_notice.py -> "75 passed"
- LODESTAR non-browser: surface_uid, studio_api, restore_api, launch, schedule_actions, schedule, bounds, unique_id,
  review_findings, change_log_complete, data_date, intake -> "209 passed"; test_lodestar_server.py -> "173 passed"
- tests/lodestar/test_lodestar_pyz.py -> "2 failed, 34 passed": test_committed_pyz_is_byte_identical_to_a_fresh_build,
  test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim, naming EXACTLY the 10 changed members
  (REBUILD NEEDED, as the builder said). On the scratch rebuilt copy (py310/repo + tests + .githooks/pre-commit):
  "36 passed" (without the hook file 2 env-artifact reds: test_no_shipped_name_is_one_the_precommit_hook_blocks,
  test_mutation_blocked_member_names_are_caught — FileNotFoundError .githooks/pre-commit; sandbox only).
- tests/reports WHOLE: see the sweep above (D1 + 2 environment reds).

## Nits / residuals (reproduced or read; not blocking on their own)
- N1 half-loaded pair (one schedule slot mapped, the other EMPTY): takeaway "Nothing to compare yet — PRIOR holds
  March.xml." — the empty slot is never named and nothing says what to drop; the Excel words say "One list loaded — drop
  the other slot to compare." (in-process studio_state; brief task 4: "say what was read and what to choose").
- N2 LODESTAR_COMPARE_EXPLAINER, shown beside a SCHEDULE pair, keeps Polaris²'s "With a Unique ID column in both lists a
  task is matched by its id …" and "A name repeated under one swimlane pairs copy for copy on an identical date; copies
  left over in both lists are DUPLICATE NAME" — a schedule pair never pairs by name (two_tasks), so never DUPLICATE NAME.
  Outside the census's patterns (no "column X").
- N3 census attribution conflates equal tokens: under mutant T, uid_card is charged for "column B" it composed and
  _ids_card DISCARDED (both arms of sheet_or_schedule are evaluated eagerly) because matching_notice's "column B" reached
  a surface. The census names the right function too, so no kill is lost; a message can name an innocent one.
- N4 the census reads a PDF one Tj literal at a time; a sheet word split over a wrapped line (two Tj) would be missed
  (UNVERIFIED that any current sentence straddles; my probe also joins them).
- N5 M1 (PRIOR Excel, CURRENT schedule): the deck/PDF legend "check = complete (column F)" is false of the CURRENT
  schedule's checks — identical on base (pre-existing; not B11's regression, but inside G30's "nothing false").
- N6 lodestar_schedule's let-go words (_why_not_held, B11) are unreachable from any action (S1 equivalent) and untested.
- N7 The return's numbers "39 failed / 53 passed" and "1,104 / 88 / 88" are an earlier file's; the final file measures
  42 failed / 54 passed on base and 1,112 / 90 / 90 / 106. Testimony, not a defect.
- Browser: `PYTHONPATH=wt/B11/src pytest tests/lodestar/test_lodestar_studio_browser.py tests/lodestar/test_lodestar_launch_browser.py -rfEs`
  -> "69 passed in 50.66s" (real Chromium; 0 skipped) — the tour, drop hint ("never guesses") and launch words hold.

## Worktree after every check: unchanged (git status: the same 10 M + the new test file; caches only ignored; pyz untouched).

## VERDICT: NOT READY — 5 defects reproduced (D1-D5), the census's completeness claim refuted.
 D1 an existing pin RED on the tree, unreported (tests/reports/test_onepager_schedule_shapes.py:271; green on 1b59ed73).
 D2 G48 unfixed for a pure SCHEDULE pair: "row 6 (…, Unique ID 21) and prior row 6 (Unique ID 20) share a swimlane and a
    name…" and "2 prior and 1 current row(s) matched by Unique ID" (page, /api/state, Excel) — the builder's "never
    reached by a schedule pair" is false; compare_onepager_docs passes the census's AST guard with one helper call.
 D3 B11 regression, mixed pair PRIOR schedule / CURRENT Excel: "Solid is the current schedule", "a check marks what the
    file stores as 100 % complete", "2 at 100 % complete" (page, /api/state, PPTX, PDF) — false of the Excel current list
    whose words were true on base (task 3: an Excel list's sentences keep their bytes).
 D4 garbled mixed refusal: "…not held: the PRIOR's the slide was restored from its record; the CURRENT's LODESTAR holds …".
 D5 census survivors (not equivalent; each reverted sentence shown on a real surface): I (compare capacity "rows of the
    sheet"), P (renames note "column B … a row number"), K2 (Excel sheet tab "Skipped rows" — no sheet name is read),
    L2 (workbook link note "no usable item"), J2 (compare window cut "row(s)").
 Held: ownership; baseline; 96 green / 42 red-by-name (24 behavioural); 14 of 19 own mutants killed by name + E killed,
 S1 equivalent; tripwire 22 passed; POLARIS² pins 75 passed; LODESTAR 209 + 173 + 69 browser passed; pyz 2 lockstep reds
 only (REBUILD NEEDED, 10 members); ruff/format/mypy/bandit clean; Python 3.10 archive run identical.
- Cleanup: two __pycache__ dirs (src/schedule_forensics/, src/schedule_forensics/reports/, mtime 18:49:56, made by a test subprocess during the reports sweep) removed so the worktree is exactly as found.
