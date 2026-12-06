# B5-verify — independent adversarial verification of stage B5 (session 6)

Verifier scratch: /tmp/claude-0/s/860729141718/scratchpad/build/B5-verify/
Worktree under test: /tmp/claude-0/s/860729141718/scratchpad/wt/B5 (HEAD 24e70cb3; NOT edited by me)
Builder's notes and return = TESTIMONY.

## (0) setup
- `git -C wt/B5 status --short` -> 4 paths, all STAGED (index mtime 17:02:02, after the last edit 16:58:38 — someone
  ran `git add`; STAGE-RULES forbids the builder to; harmless to the content, noted):
  M pptx.py, M onepager_actions.py, A tests/reports/test_deck_fallback_schedule.py, M tests/reports/test_pptx_libreoffice_interop.py.
  No untracked files (`--untracked-files=all`).
- baseline: `git archive 24e70cb3 src | tar -x -C B5-verify/base24` then
  `diff -rq B5-verify/base24/src build/B5/before/src -x __pycache__` -> rc 0 (IDENTICAL): the builder's before/src IS 24e70cb3's src.

## (1) only B5-owned files changed
- `git -C wt/B5 diff --cached --stat` -> 4 files: reports/pptx.py (+47/-?), web/onepager_actions.py (204 +-), tests/reports/test_deck_fallback_schedule.py (NEW, 931), tests/reports/test_pptx_libreoffice_interop.py (144 +-).
  All four are B5's per the plan's ownership table. Inside them (read line by line in the staged diff):
  * pptx.py: module-doc paragraph, `_K` TypeVar, `_ids` docstring, NEW `_handed`, `facts=None` keyword on both painters, and
    `**_handed(...)` / `**was` / `**now` added ONLY to the item-record kwargs. No geometry, colour, text-run or shape call changed.
  * onepager_actions.py: imports; `_from_shapes` (owned); `_payload_from_deck` (owned); NEW helpers `_SCHEDULE_SHEET`, `_marked`,
    `_text`, `_facts`, `_compare_facts`; `onepager_pptx` / `compare_pptx` each gain ONE kwarg line (`facts=`) — as the brief allows.
    OUTSIDE the brief's list: `restore_export` (B4's) — 2 computing lines + a conditional call + comment. DECLARED by the builder (D1).
    Necessity checked: `_from_shapes`'s only caller is that branch and it cannot know the marked slots otherwise -> deviation is
    minimal and needed; keeps the two-argument call when nothing is marked (B4's stub test).
  RESULT: HOLDS (one declared, necessary deviation into B4's function).

## (2) red/green
- import proof (my pytest plugin build/B5-verify/plugins/vwhere.py prints the package at start and the roots of EVERY loaded
  schedule_forensics module at the end).
- GREEN worktree: `cd wt/B5 && PYTHONPATH=wt/B5/src:<plugins> python -u -m pytest tests/reports/test_deck_fallback_schedule.py -q -p no:cacheprovider -p vwhere -rA`
  -> "23 passed in 1.31s" rc 0; roots ['.../wt/B5']  (logs/green_newfile.txt)
- RED baseline: same with PYTHONPATH=B5-verify/base24/src (MY extraction of 24e70cb3) -> "11 failed, 12 passed in 1.67s" rc 1;
  roots ['.../B5-verify/base24'] (logs/red_base_newfile.txt). Each red is behavioural:
  * deck-lost-record [timeline]/[compare] :460 — the generic Excel sentence, restored as an Excel list;
  * mixed [current]/[prior] :518 — sentence without the schedule's clause;
  * sheet-parser twins [date-like]/[five-digit] :547 — the sheet parser's items ({'': ...} fabricated keys/names);
  * facts test [timeline]/[compare] :803 KeyError 'facts' — the export action hands no facts (structural, but the claim IS false);
  * percent-spelling :890 KeyError 'percent' — alt text has no percent;
  * excel-item-never :911 `assert ([])` — no restored item has percent 0.0;
  * marked-slot-lacks-facts :929 — restored, not refused.
  GREEN ON BASELINE BY DESIGN (must-holds; red only under a mutant): excel-deck-gains-no-key x3, no-alt-text x2, census x2,
  title-marker x5. -> covered by MY mutants in (3).
- LibreOffice module (ALONE): worktree "21 passed in 8.08s" rc 0, LibreOffice 24.2.7.2 RAN (no skip) (logs/green_lo.txt).
  BASELINE src + the changed module: "21 passed in 8.66s" rc 0 (logs/base_lo.txt) — the NEW witness
  `test_a_schedule_fed_compare_with_a_target_and_both_switches_survives_libreoffice` is GREEN BEFORE B5: it witnesses B4's
  record through a re-save, and B5's own change (alt text) is invisible on 24.2 (drops every descr). Its red therefore exists
  ONLY under a mutant -> MY mutant in (3). (Not a defect: the brief asks the witness; it is not B5-src-sensitive here.)

## (4) MY probe of the central claim, REAL fixtures, the REAL route (written independently of the builder's tests)
- probes/vhttp.py (a live LODESTAR server, `serve(0)`, loopback, ports 8797-8813/47931 avoided; multipart uploads, JSON
  studio calls, GET downloads) + probes/v4_fallback_real.py. Per case: upload schedule(s) -> /api/mapping (+2 extras)
  [-> /api/target + /api/slack show=on change=on] -> /api/today -> /api/links add -> GET /export/{pptx,pdf,xlsx}; MY record
  stripper (parses [Content_Types].xml and every .rels with ElementTree, drops customXml/*, asserts none left) -> POST
  .../restore/upload on a FRESH server FROM THE OTHER PAGE -> compare. Oracles: the LIVE session A, and control C = the
  UNSTRIPPED deck restored on a fresh server (B4's path).
  `cd wt/B5 && PYTHONPATH=wt/B5/src python probes/v4_fallback_real.py wt/B5 logs/v4_results.json` rc 0, 0 errors
  (logs/v4_fallback_real.txt, logs/v4_results.json). module printed = wt/B5/src.
- 12 cases: Timeline TP1 (WBS), TP3, EVM2 (UID 25 the earlier-start Milestone), Hard_File (141 drawn, 39 one-day tasks),
  TP5 (120), commercial_construction (em-dash Title), jacked_up_1; Compare TP4 v1->v2 (target 17), TP4 v4->v5, EVM1->EVM2
  (target 14), Hard_File->updated (target 100, 141+141), Project2->Project5 (target 50, 144+144).
  RESULTS:
  * landed on its own page from the other page: 12/12; derived 'schedule' on every slot: 12/12.
  * every drawn task's (lane, name, stored start, stored finish, shape, percent, milestone) by Unique ID == the live doc's:
    12/12, 0 differences; drawn counts equal (e.g. 141/141, 144+144).
  * THE WHOLE SLIDE (`/api/state`'s layout JSON, deep-diffed): identical to the live slide in 10/12. In 2/12 (Hard_File->
    updated: 2 paths; Project2->Project5: 40 paths) ONLY `summaries[*].lines` differ — the CHANGE SUMMARY's lines, same
    changes, another ORDER (ties "in sheet order", `onepager_compare.summary_lines`); control C (record kept) == live in
    12/12, so the fallback causes it. SCOPED (probes/v5_excel_order.py): the SAME pairs as EXCEL lists through the same
    route reorder identically on the BASELINE 24e70cb3 (2 and 41 paths) and on the worktree -> PRE-EXISTING (ADR-0544's
    rebuild in painting order; a deck carries no sheet order), inherited, not introduced by B5. Not seen by the brief's
    tests (they compare per-UID dicts). For F/README: "the change summary's tie order" is also what a deck without its
    record loses.
  * links restored (1 -> 1 where one was added); title attr '' before and after (no prefill).
  * Title census, slide title EMPTY: the file's Title, task 0's name and every 12+-char alphanumeric run of them, in
    UTF-8/cp1252/UTF-16LE/BE (+hex)/XML- and JSON-escaped/PDF-literal-escaped forms, over every layer (file, every zip
    member inflated, every PDF stream raw+inflated): live exports 0 hits in 12/12; re-exports after the fallback 0 hits
    12/12; the restore sentence 0 hits. No needle legitimately in a drawn name or file name (checked, none excluded).
  * POSITIVE CONTROL (probes/v6_census_control.py, vcensus.py = the same functions): title SET to the Title -> found in
    pdf (file + inflated), pptx (customXml record + slide1.xml), xlsx (a sheet) for Timeline TP1 and Compare TP4: the
    census sees all three carriers.
  * F1 REPRODUCED (real fixtures, real route, 12/12): after the fallback the page shows "Read with an assumption — Nothing
    is drawn yet: choose the field that names each task's swimlane and the flag that marks the tasks to draw." beside a
    slide with drawn rows (FALSE), and the RE-EXPORTED .xlsx carries it (Notes table) — pptx/pdf do not. The builder
    disclosed it (open issue F1, patch for B10/B11's file). Severity: a false sentence leaves the machine in a workbook
    re-exported from a fallback-restored schedule slide (G30/B11's "no false sentence about a schedule").

## (3) MY mutants — 16, in a scratch COPY (build/B5-verify/mut/work: wt/B5's src+tests+lodestar+pyproject, the LibreOffice
## control deck added), a fresh src per mutant, every anchor asserted to occur ONCE, ONE pytest at a time, the copy proven
## imported by my vwhere plugin on every run. mut/mutants.py, mut/run.py, mut/campaign.log, mut/MV*.out
- CONTROL (unmutated copy): new file + tripwire "45 passed in 3.96s" rc 0; LibreOffice module "21 passed in 8.73s" rc 0.
- MV01 census must see the PDF (Title appended to the PDF footer only) -> "1 failed" census[timeline] `AssertionError: pdf` KILLED
- MV02 census must see the XLSX (left-out NAMES into the workbook Notes only) -> census[timeline] `AssertionError: xlsx` KILLED
- MV03 census must see the PPTX slide text (a digest in the deck footer only) -> census[timeline] `AssertionError: pptx` KILLED
- MV04 the Title in no byte (EMPTY slide title filled with the file's Title in the Title shape's settings) -> census[timeline] `pptx` KILLED
- MV05 refusal by name (a marked slot lacking facts GUESSED 0 %/task) -> test_a_deck_whose_marked_slot_lacks_the_facts_is_refused_by_name KILLED
- MV06 shape guessed from the dates -> deck-lost-record[timeline]+[compare] (+5 more) KILLED
- MV07 measured bound "with facts only the alt text differs" (a fact leaks into a milestone's shape name) -> facts test[timeline] :842 KILLED
- MV08 "without facts, today's bytes" (an Excel item handed shape=task) -> excel-deck x3 + TRIPWIRE test_record_2_2
  ::test_an_export_of_an_excel_list_session_is_lodestar_2_4_0s_bytes[timeline-pptx]/[compare-pptx] ("8 failed, 37 passed") KILLED
- MV09 G27 (an extra's value in alt text) -> no-alt-text[timeline]+[compare] KILLED
- MV10 Title marker on the wrong slots (Compare -> "list") -> title-marker[schedule pair]+[mixed pair], deck-lost-record[compare], mixed x2 KILLED
  (my log said PARTIAL: my FAILED-regex cut ids at the space in "[schedule pair]"; MV10.out shows the full ids red)
- MV11 LibreOffice witness (record drops left_out) — first run SKIPPED (my copy lacked 00_REFERENCE_INTAKE/mpp's control deck:
  environment, not a survivor); with the deck: "2 failed, 19 passed" — the witness by name, "the deck AS WRITTEN does not
  restore the session it was exported from: ['onepager_prior', 'onepager_current']" KILLED (LibreOffice ran)
- MV12 PRIOR percent of a row drawn once ignored -> deck-lost-record[compare], mixed[prior] KILLED
- MV13 a Milestone's STORED start replaced by its finish -> deck-lost-record[timeline]+[compare] (+3) KILLED
- MV14 percent spelled str(float) -> percent-spelling test + facts x2 KILLED
- MV15 G36 a digest in the alt text -> census x2 + no-alt-text x2 + facts x2 KILLED
- MV16 the sentence stops naming the driving slack -> deck-lost-record[compare], mixed x2 KILLED
- SURVIVORS: 0. (Considered and NOT run as equivalent: `_marked` truthy-vs-=="schedule" — only "schedule" is ever written;
  `_facts` handing "" for an Excel doc — `_ids` drops falsy values, so no byte changes.)

## (4b) supplementary real-route cases (probes/v7_supplement.py; logs/v7_results.json, v7_supplement.txt)
- TP1 Timeline + date window 2026-03-01..08-31 (18 of 27 in the window) and TP4 v1->v2 Compare + window (12+12 of 15+15):
  0 fact diffs, the WHOLE slide identical to the live slide, links 1->1, census clean.
- CAPACITY: Large_Test_File Timeline (2125 selected, 141 drawn, 1984 left off) and LTF->LTF2 Compare (124+124 drawn, 2001
  left off): 0 fact diffs on every drawn task; every drawn item placed identically; the slide differs ONLY by what the
  restore sentence names as lost ("tasks the slide left off … past what one slide holds"): `left_off`, the notes, the
  subtitle's counts (2125 -> 141 items), and on Compare the summaries' counts/lines (computed over the restored rows
  only). Same behaviour as an Excel list's fallback (pre-existing design); named, not a B5 defect.

## F1 (the builder's open issue) — VERIFIED independently
- reproduced by my real-route probe on 12/12 real cases (page notice + re-exported .xlsx Notes; not pptx/pdf).
- the builder's patch build/B5/lodestar_schedule_fields_lost.patch, split by me into its test hunk and src hunk, applied to a
  FRESH copy (mut/work): test hunk alone -> `-k fields_are_not_known` "2 failed, 23 deselected" (`('Nothing is ...ks to
  draw.',) == ('The fields ...hoose them.',)`); + src hunk -> new file + tests/lodestar/test_lodestar_schedule.py +
  tests/reports/test_session_payload_schedule.py "147 passed in 12.99s" (builder said 146: its file had one test fewer then).
- `patch -p1 --dry-run` of the src hunk on a COPY of wt/B10's lodestar_schedule.py -> applies cleanly (rc 0).
  B5 and B10 change no common file (git status of both worktrees).

## (4c) an edge the brief's tests and my first probe did not reach: a date window that leaves a moved row's CURRENT side
## beyond its edge (drawn as a ghost + a cut arrow, NO solid shape -> the deck carries no current-side record for it)
- probes/v8_window_edge.py (actions-level; picks, per real pair, the first row whose current side lies wholly after its
  prior side, and a window ending the day before its current start):
  WORKTREE, schedules: TP4 v4->v5 UID 19, EVM1->EVM2 UID 19, Project2->Project5 UID 33: LIVE row status 'slipped'
  (label = the CURRENT dates) -> after the deck lost its record: 'removed' (label = the PRIOR dates). A FALSE status on the
  restored slide ("removed" for a task that slipped beyond the window).
  SCOPED: identical on the BASELINE 24e70cb3 with Excel lists, on the baseline's pre-B5 schedule fallback, and on the
  worktree with Excel lists -> PRE-EXISTING (ADR-0544's fallback: `prior = ghosts + unchanged`, `current = solid shapes`),
  not introduced by B5, not fixed by it. The sentence's "tasks the slide left off (outside its window …)" does not cover
  it: the row IS drawn. For the lead / a separate task (not B5's files' scope as briefed).
- (TP4 v1->v2 and v2->v3: no row moves wholly later; skipped.)

## (5) TRIPWIRE
- `cd wt/B5 && PYTHONPATH=wt/B5/src:<plugins> python -u -m pytest tests/reports/test_record_2_2.py -q -p no:cacheprovider -p vwhere`
  -> "22 passed in 2.89s" rc 0, roots ['.../wt/B5'] (logs/tripwire.txt). HOLDS.
- the brief's must-holds + gate files, ONE process: test_pptx_roundtrip, test_onepager_date_runs, test_onepager_window,
  test_session_payload_schedule, test_lodestar_restore_api, test_session_payload_uid, tests/lodestar/test_lodestar_pyz.py ->
  "2 failed, 364 passed, 1 skipped in 178.01s" (logs/gate_mustholds.txt): the 2 = test_lodestar_pyz.py
  ::test_committed_pyz_is_byte_identical_to_a_fresh_build and ::test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim,
  naming ONLY reports/pptx.py and web/onepager_actions.py (EXPECTED: REBUILD NEEDED); the skip = test_onepager_date_runs.py:1795
  (LODESTAR_PRISTINE_SRC unset: environment). The named must-holds (date_runs ::test_added_2_4…, ::test_the_layout_json…,
  window ::test_without_a_window…, roundtrip ::test_the_record_round_trips…[timeline|compare]) collected (`--co`, 5) and green in that run.

## (6) whole-tree static gate, in the worktree (each command's OWN exit code)
- `ruff check .` rc 0 "All checks passed!"; `ruff format --check .` rc 0 "1568 files already formatted";
  `PYTHONPATH=wt/B5/src python -m mypy src/` rc 0 "Success: no issues found in 195 source files" (logs/mypy.txt);
  `bandit -q -r src` rc 0 (nosec WARNINGs only; logs/bandit.txt). HOLDS.

## (7) archive members edited (reports/pptx.py, web/onepager_actions.py): a scratch build in a scratch COPY, Python 3.10
- copy: build/B5-verify/pyzcopy (wt/B5's src + tools/lodestar + lodestar, __pycache__ removed). Builder invoked BY THE COPY'S
  ABSOLUTE PATH from /tmp: `python <copy>/tools/lodestar/build_lodestar.py` -> "wrote lodestar/LODESTAR.pyz (1,590,907 bytes,
  59 members)" rc 0. sha256 before/after: worktree 26dfaafd96d9f264 -> 26dfaafd96d9f264 (untouched), main tree
  b839a60a56db1cc1 -> b839a60a56db1cc1 (untouched), copy 26dfaafd -> d296242f. Both edited members == the worktree's files.
- MY probe py310/probe310.py (std-lib only; runs the ARCHIVE's code): `python3.10 -I -S -B probe310.py <copy pyz> wt/B5/tests/fixtures`
  -> "python 3.10.20 | checks 12 | schedule_forensics modules all from the archive: 35 | non-std-lib, non-archive modules:
  ['__main__']" + "PY310 B5-VERIFY OK" rc 0 (logs/py310.txt): EVM2 Timeline deck stripped (my stripper) -> restored from the
  OTHER page as a schedule, facts per UID == live, UID 25 a Milestone with stored start 2012-09-21, the sentence; Title in no
  pptx/pdf/xlsx layer with an empty slide title; TP4 v1->v2 (target 17, both switches) stripped -> both sides' facts == live,
  the pair's state not guessed (target None), the Compare sentence.
- TEETH: the same probe on the worktree's COMMITTED pre-B5 archive -> "AssertionError: alt text lacks the facts" rc 1.

## (4d) hostile alt text through B5's fallback (probes/v9_hostile.py, TP1 deck stripped, ONE item's alt text edited)
- refused BY NAME, session untouched: percent nan / inf / 1e309 / '' / key dropped; shape 'diamond' / ''; uid 'abc' / '';
  start 2026-13-45; start after finish; finish 'x'. RESTORED: the unedited control (37.5), a numeric 12, a 10,000-char name,
  a list as lane (str() of it), prior_percent on a Timeline (ignored), and percent -5 / 250 (B4's `_values_of` takes any
  finite number: an out-of-range percent no export writes is NOT refused — B4's reader policy, pre-existing to B5; noted).
  NO exception escaped `restore_export` in 19 cases (no 500 path).

## (4e) "without facts, today's bytes; with facts only the schedule decks' alt text moves" — MY byte comparison
- probes/v10_bytes.py run once per tree (fixed dates; 5 sessions x pptx/pdf/xlsx): excel-timeline, excel-pair (UID column),
  schedule-timeline (TP1, 2 extras), schedule-pair (TP4 v1->v2, target 17, both switches), mixed-pair (Excel prior with UIDs,
  schedule current). Worktree vs BASELINE 24e70cb3: 12/15 IDENTICAL (every PDF, every workbook, both Excel decks); the 3
  schedule decks differ ONLY in ppt/slides/slide1.xml, identical OUTSIDE the descr attributes, same descr count, gained keys
  only ['percent','shape'] (+ 'prior_percent' on the pair), every pre-existing key's value unchanged (asserted). HOLDS.

## (4f) spot check of the builder's released-reader table (testimony for the README), released 2.4.0 only
- `git show bb33bd23:lodestar/LODESTAR.pyz` (read) -> rel240/archive/ (its own folder; VERSION "2.4.0"); inputs made by the
  WORKTREE (rel240/scripts/make_inputs.py: EVM2 + Hard_File Timeline decks, record kept / stripped by MY stripper);
  `python3.10 -I -S -B rel240/scripts/read240.py` (logs/rel240.txt):
  * with its record: "Nothing restored from EVM2.pptx: the record is format 4; this program reads formats 1 and 2." (both files)
  * stripped: the GENERIC sentence "… Rebuilt from the deck's shapes — its record was gone — so what no shape carries is not
    restored: rows the slide left off (skipped, outside its window, or past what one slide holds) and the risk register.";
    Hard_File one-day TASKS drawn as diamonds 39 of 39; EVM2 UID 25 (Milestone starting earlier) drawn as a BAR; percent:
    2.4.0's item has no percent field at all (0 of 14 / 0 of 141).
  -> MATCHES the builder's rows for 2.4.0. 2.2.1 / 2.2.2 and the PDF/Excel rows NOT re-run by me (UNVERIFIED by this verifier).

## VERDICT: PASS-WITH-ISSUES
- All seven checks HOLD: (1) only B5's files (one declared, necessary 2-line deviation into B4's restore_export); (2) 23
  green / "11 failed, 12 passed" on my 24e70cb3 extraction, every red behavioural; the 12 must-holds + the LibreOffice witness
  (green before B5 by design) red under my mutants; (3) 16 own mutants, 16 KILLED BY NAME, 0 survivors; (4) real fixtures,
  real route: every drawn task's facts back exactly in 12+4 cases, the whole slide identical where nothing is left off and no
  change-summary tie reorders, the Title in no byte of any carrier with an empty slide title (census proven able to see all
  three carriers); (5) tripwire "22 passed"; (6) ruff/format/mypy/bandit rc 0; (7) scratch build + Python 3.10.20 OK, teeth shown.
- DEFECTS / ISSUES:
  D-1 (OPEN, disclosed by the builder as F1; reproduced 12/12): after a deck-fallback restore the schedule document's notes say
      "Nothing is drawn yet: choose the field that names each task's swimlane and the flag that marks the tasks to draw." beside
      a drawn slide — shown on the page ("Read with an assumption") and WRITTEN into a re-exported workbook's Notes table.
      Cause: the fallback's lane/include "" (no mapping may ride in alt text, G27) + B2's schedule_sentences
      (web/lodestar_schedule.py, B10's/B11's file). The builder's patch: verified red -> green ("147 passed") on a copy and
      applies cleanly to B10's version. NEEDS THE LEAD to apply after B10.
  P-1 (PRE-EXISTING, not B5's; reproduced on baseline Excel lists too): Compare + date window, a row whose CURRENT side lies
      beyond the window (ghost + cut arrow, no solid shape) comes back from a stripped deck as REMOVED with its prior dates
      (live: SLIPPED) — TP4 v4->v5 UID 19, EVM1->EVM2 UID 19, Project2->Project5 UID 33. A false status on the restored
      slide that the restore sentence does not name.
  P-2 (PRE-EXISTING, not B5's; same on baseline Excel lists): the Compare CHANGE SUMMARY's tie order ("in sheet order") is
      not carried by any deck; after the fallback 2 of 7 real pairs show the same lines in another order (Hard_File->updated
      2 paths, Project2->Project5 40). The brief's tests compare per-UID dicts and cannot see it.
  O-1 (observation, B4's reader): a percent outside 0..100 (-5, 250) in a deck's alt text / a record is accepted.
  O-2 (process): the four changed paths are STAGED in the worktree index (written 17:02, after the last edit) — someone ran
      `git add`; content unaffected.
- UNVERIFIED by me: LibreOffice 26.2 (CI's image, keeps alt text); real PowerPoint/Keynote/Google Slides; the released 2.2.1 and
  2.2.2 rows and the PDF/Excel rows of the builder's table; the whole suite.
- For memory (learned in THIS verification, by execution): `python -I` IGNORES PYTHONPATH — a probe run with -I from a worktree
  silently imports the MAIN tree's editable install (my first survey printed the main tree's path); and
  tests/reports/test_pptx_libreoffice_interop.py needs 00_REFERENCE_INTAKE/mpp/Politte Schedule Tool.pptx — a scratch copy
  without it SKIPS the module, which a mutation run reads as a survivor.
