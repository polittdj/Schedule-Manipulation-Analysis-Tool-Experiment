# B6 — independent adversarial verification (session 6, 2026-12-04)

Verifier notes, written AS I GO. Worktree under test: /tmp/claude-0/s/860729141718/scratchpad/wt/B6 (detached
bc5728d4, NOT edited). Pristine: /tmp/claude-0/s/860729141718/scratchpad/wt/pristine (bc5728d4, clean).
Scratch (mutants, probes): /tmp/claude-0/s/860729141718/scratchpad/build/B6-verify/
Read: COMMON-S6.md, brief B6.md, STAGE-B-PLAN.md §B6 + ownership table, CONTRACT.md (rulings 1-14, G18 G23 G28-G30
G34 G35 G38-G42 G48-G51, D3 D6), STAGE-RULES.md, the builder's notes (testimony).

## State
- `git -C wt/B6 status --porcelain --ignored`: M onepager.py, M onepager_compare.py, M schedule_slack.py,
  M lodestar_studio.py, ?? tests/reports/test_onepager_schedule_tables.py; ignored only .mypy_cache/ .ruff_cache/.
  No .py under docs/ (find docs -name '*.py': none).
- main tree moved to c67e281f since bc5728d4: CONTRACT.md only (rulings 12-14 recorded) — no src change.

## Checks
### (1) ownership — every changed file is B6's (plan §1 "Files owned")
- `git diff -U0 | grep '^@@'`: onepager.py — every hunk inside `onepager_tableset` (def at :3819, next def :3878).
  onepager_compare.py — docstring layering line, imports, CompareRow (+5 fields), CompareDoc (+5 fields), new
  has_slack / same_slack_day / slack_day_note / _slack_change, compare_onepager_docs, **compare_json**, new
  SLACK_HEADERS / extras_headers / slack_cell, compare_tableset. schedule_slack.py — MINUS + format_signed_days only.
  lodestar_studio.py — imports, `_data_drawer`, new `_extras` / `_days` / `_signed_days`, `_compare_rows`, `_change_log`
  (both called ONLY from `_data_drawer`, :894 — grep). New test file: B6's (NEW) row.
- VERDICT: all 5 files are in B6's column. Note: `compare_json` is outside the brief's named functions
  (`compare_tableset` + "what the comparison's rows must carry") — a consequence of the Decimal fields; it has NO
  caller in src (grep `compare_json\b`: only its def). Not a file-level violation.
- `onepager_actions.py` (B6-owned workbook builders) NOT touched — the workbooks call the tablesets.
- CompareLayout / PlacedCompare embed no CompareRow / CompareDoc (ast scan of annotations): the layout's JSON
  (`asdict(layout)`) cannot gain the new fields. Other CompareRow builders pass <=17 positional args (risk rows
  :1595, tests/reports/test_onepager_layout_rules.py:789, test_onepager_risks_layout.py:256): defaults keep them.
- `window_compare` scopes with `replace(doc, rows=…)` (:1003) — the new fields survive a date window (READ; executed
  below in the window probe).

### (2) GREEN on the worktree src (import path proven INSIDE pytest by a scratch plugin `-p whereami`)
`cd wt/B6 && PYTHONPATH=wt/B6/src:B6-verify/plugins python -u -m pytest -p whereami tests/reports/test_onepager_schedule_tables.py -q -p no:cacheprovider -s`
-> rc 0; "[whereami] schedule_forensics -> …/wt/B6/src/schedule_forensics/__init__.py"; "12 passed in 10.32s" (logs/green.txt)

### (3) RED on the pristine src (same test file from the worktree)
`cd wt/B6 && PYTHONPATH=wt/pristine/src:B6-verify/plugins python -u -m pytest -p whereami tests/reports/test_onepager_schedule_tables.py -q -p no:cacheprovider -s --tb=line -rf`
-> rc 1; "[whereami] … -> …/wt/pristine/src/…"; "12 failed in 3.72s" (logs/red_pristine.txt). Every one RED BY NAME at a
behavioural assertion — no collection error: 5 AssertionError on headers / complete cells (:376 :488 :740 :791 :828),
6 KeyError 'Prior driving slack (working days)' (:402 :569 :639 :659 :675 :698), 1 KeyError 'prior_slack_days' (:443).
- Caveat (scope of the red): two tests are red on pristine ONLY because the slack column is absent —
  `test_a_change_of_slack_alone_is_not_a_change_log_entry` (its log rule holds on pristine) and
  `test_the_change_is_the_difference_of_the_shown_values_where_rounding_differs` (its rounding rule): their teeth
  for their OWN rule are only the mutants (builder's M8 / M2) — re-tested by my own mutants below.

### (5)+(7) MUST-HOLD before / after (10 files: record_2_2 [tripwire], compare_uid, lodestar surface_uid, web
surface_uid, schedule_shapes, change_log_complete, lodestar_schedule, studio_api, schedule_slack, schedule_model)
- before, pristine src: rc 0 "322 passed in 47.37s" (logs/musthold_before.txt)
- after, B6 src, + the new file: rc 0 "334 passed in 59.51s" (logs/musthold_after.txt) = 322 + 12.
- ABSENT (B4/B5 unbuilt, P1 confirmed in wt and main tree): tests/reports/test_deck_fallback_schedule.py (B5's carrier
  census, a MUST-HOLD) and tests/reports/test_session_payload_schedule.py — cannot run; my own carrier census below.
- tripwire alone: `PYTHONPATH=wt/B6/src:… pytest -p whereami tests/reports/test_record_2_2.py -q -p no:cacheprovider -s`
  -> rc 0 "22 passed in 3.03s" (logs/tripwire.txt)

### (6) gate in the worktree
- `ruff check .` (0.16.9, whole tree) -> rc 0 "All checks passed!"
- `ruff format --check .` -> rc 0 "1562 files already formatted"
- `PYTHONPATH=wt/B6/src python -m mypy src/` -> rc 0 "Success: no issues found in 194 source files"; `-v` shows
  BuildSource base_dir=/…/wt/B6/src for onepager_compare / schedule_slack (the worktree's files were checked).
- `bandit -q -r src` -> rc 0 (633 lines of nosec/manager WARNINGs only; none is a finding).
- (By-product: ruff/mypy wrote their ignored caches .ruff_cache/.mypy_cache in the worktree — no tracked file touched.)

### (4) my own mutants (mut/run_mutants.py; each a FRESH copy of wt/B6/src under B6-verify/mut/<id>/src, anchors
checked exactly-once, ONE pytest per mutant from the worktree with PYTHONPATH=<copy>:plugins, `-p whereami` proving
the copy was imported). Command: `cd B6-verify/mut && python3 -I run_mutants.py` (logs/mutants_run1.txt, mutants.json)
| id | rule attacked | result |
|---|---|---|
| MV-A | G39 no target -> no column (has_slack ignores `target is None`) | KILLED 2: test_they_are_filled_with_the_switch_off_and_absent_with_no_target, test_a_schedules_tables_carry_no_row_column_… |
| MV-B | sign: `+0.00`, never −0.00 (sign from the UNROUNDED value) | KILLED 1: test_excel_holds_floats_and_an_empty_cell_and_the_drawer_a_sign_and_a_dash |
| MV-C | rounding: 2 dp in Excel (slack_cell rounds to 1 dp) | KILLED 3: ssi law-2, compare_json, rounding-differs |
| MV-D | carried field: extras follow the CURRENT selection (prior's passed) | KILLED 2: three_slack_columns…, each_selected_field… |
| MV-E | carried field: ADDED row has no "was" | KILLED 2: switch_off…, removed_row… |
| MV-F | refusal sentence names BOTH day lengths (prior's twice) | KILLED 1: across_two_day_lengths… |
| MV-J | sign of the change: current − prior (flipped) | KILLED 6 |
| MV-K | the day note in the Excel Notes table (dropped there) | KILLED 1: across_two_day_lengths… |
| **MV-G** | extras in the CURRENT **selection order** (sorted by key at all 6 sites) | **SURVIVED — "12 passed in 12.08s"** |
| **MV-H** | missing extra value = an EMPTY cell in Excel (`or None` dropped: '' text) | **SURVIVED — "12 passed in 11.34s"** |
| **MV-I** | missing extra value = an em dash in the drawer (blank instead) | **SURVIVED — "12 passed in 11.74s"** |

Non-equivalence of the 3 survivors PROVEN by probes/extras_probe.py (own MSPDI: current selects Stage(Text3) THEN
Phase(Text2) — selection order != key order; task 2 stores no Phase, task 3 no Stage):
`cd B6-verify/probes && python extras_probe.py <src>` for wt/B6/src and each mutant copy (logs/extras_*.json):
- B6 (correct): headers "… Stage (Text3), Phase (Text2)"; compare tail "Prior Stage, Current Stage, Prior Phase,
  Current Phase"; a missing value None -> NO <c> element in the sheet; drawer "—".
- MV-G: every table reorders to "Phase (Text2), Stage (Text3)" (key order) — tests stay green.
- MV-H: Compare sheet row 3 gains `<c r="Q3" s="0" t="inlineStr"><is><t></t></is></c>` and `…T3…<t></t>…` (empty TEXT
  cells where G34 says an EMPTY cell); timeline rows '' — tests stay green.
- MV-I: drawer cells "" where B6 writes "—" (Timeline and Compare drawers) — tests stay green.
=> 3 DEFECTS (test gaps): the brief-named rules "in selection order" (task 5) and "missing: an EMPTY cell in Excel / an
em dash in the drawer" (task 3 / G34) applied to the extras are NOT pinned by tests/reports/test_onepager_schedule_tables.py
(its fixture selects PHASE(…734) then STAGE(…737) = key order, and every task stores a value for every field). The
product code on wt/B6 is right on both (probe); a regression would pass the stage's tests.

### Behaviour probes (QC-1: executed, not read)
- WINDOW (probes/window_probe.py; `python window_probe.py wt/B6/src wt/B6`, logs/window_B6.json): a schedule pair,
  target 4, switch off, Phase selected on CURRENT, date window 3/2-3/3 set on the session, through the REAL export
  action `compare_workbook` and the DATA drawer: compared headers "... Prior complete, Current complete, Unique ID,
  Prior name, Prior swimlane, Prior/Current/change driving slack (working days), Prior/Current Phase (Text2)" — no
  row column; rows 1, 2 only (3, 4 outside), slack 1.0/1.0/0.0 and 1.0/0.0/-1.0; Change log head "Unique ID,
  Swimlane, Item, Status, Change"; drawer the same with "+0.00" / "−1.00"; Timeline workbook with a window:
  "... Finish, Unique ID, Phase (Text2)" — no Source row. HOLDS under a window.
- EXCEL WORLD differential (probes/excel_world.py, MY OWN inputs: 5 hand-written lists — Unique-ID with status, no-UID
  2.1 style, UID without a status column — 10 Timeline cases + 25 ordered pairs incl. mixed UID/no-UID, each with no
  window and a mid window; facets: tableset repr, tableset xlsx, the export action's workbook xlsx, the drawer, the
  whole studio main region):
  `python excel_world.py wt/pristine/src wt/B6` vs `python excel_world.py wt/B6/src wt/B6` -> 60 cases, 300 facets,
  **0 differ**. TEETH: a copy dropping the row columns in both tablesets always -> 180/300 differ (every tableset and
  workbook facet); a copy dropping them in the drawer -> 120/300 differ (every drawer and main facet).
  `compare_json` differs on 50/50 pairs BY DESIGN (new keys, None/""/()): no product caller (grep), so no output moves.
- LAW 2 vs the PRODUCT ENGINE (independent of stage A's replica the tests use) — probes/law2_engine.py: the product's
  importer `parse_mspdi_text` + `engine.driving_slack.compute_driving_slack(…, 152)` on both SSI files, each value
  through `web.driving._shown_days` (the /path grid's figure, ADR-0554); change = engine now − engine was (Decimal):
  `python law2_engine.py wt/B6/src wt/B6` -> rows 2126, engine traced 783/783, valued 783/783, change cells 783,
  **mismatches 0**, no −0.0 (logs/law2_engine_B6.json). TEETH: on MV-J's copy 731 mismatches (uid 6123: −58.55 vs
  58.55); on MV-C's copy 663 (641.0 vs 641.05).
- CARRIER CENSUS (stand-in for B5's absent census; probes/census.py): a sentinel MSPDI pair — 9 file properties
  (Title, Subject, Author, Company, Manager, Category, Keywords, Comments, project Name), an UNSELECTED Text4 value,
  a flagged task LEFT OUT (no lane), an UNDRAWN target (unflagged, linked) with a sentinel name, both upload digests;
  target 4 set, switch OFF and ON; every member of both export workbooks (compare_workbook, onepager_workbook),
  unzipped: `python census.py wt/B6/src` -> 0 hits for all 14 sentinels (logs/census_B6.json); pristine 0 too.
  target_name held "" on both sides (G49 default, B2's). CONTROL (teeth): the same file with Owner SELECTED
  (census_control.py) -> the Owner sentinel found in all 4 workbooks — the grep sees a leak when there is one.
  UNVERIFIED: the PowerPoint / PDF carriers and the format-4 record (B4/B5 unbuilt; B6 writes into neither).
- format_days / _signed unchanged (brief task 3 "existing callers' output unchanged: prove it"): probes/fmt_grid.py,
  format_days over 5,722 Decimals (−20…20 step 0.007 + edge cases incl. −0.00, ±0.005, 1E+3), _signed over None and
  −5000…5000: pristine `4bbfa0c1ce93aab7` / `32d8c2dc531fb5a7` == B6 `4bbfa0c1ce93aab7` / `32d8c2dc531fb5a7`. And the
  diff has no hunk inside either body (format_signed_days / _signed_days are NEW, beside them).

### (8) archive members edited (all 4 src files are in build_lodestar.MODULES) — Python 3.10
- Scratch archive: imported the WORKTREE's tools/lodestar/build_lodestar.py by path and called build() (reads only),
  wrote py310/LODESTAR-verify.pyz: 58 members, 1,499,895 bytes, sha256[:12] cedc1de84cae (= the builder's scratch2
  sha: deterministic). The worktree's committed lodestar/LODESTAR.pyz (8b327b64d735) != a fresh build: REBUILD
  NEEDED, as declared. `git status` of the worktree unchanged after the build.
- `python3.10 -I py310/probe310.py <scratch.pyz> <SSI gz x2>` (a std-lib probe: a hand-built schedule pair, target
  set, switch OFF, an extra field with one empty value, a negative and a missing slack; both tablesets, both xlsx,
  both DATA drawers, compare_json; and the SSI pair's tableset/xlsx/compare_json): rc 0 on 3.10.20 (imported from the
  .pyz). 3.13.18 -I on the same .pyz and 3.13.18 on wt/B6/src: **all 10 digests and every fact identical** (e.g.
  compare_tableset.xlsx 664461d9a6a6aff9, ssi.compare_tableset.xlsx 1768f6d799a8c151). Facts: slack cells
  1:(1.0,0.0,-1.0) 2:(1.0,-1.0,-2.0) 3:(0.0,-1.0,-1.0) 4:(0.0,0.0,0.0) 5:(None,None,None); signed forms
  '+3.00 d','−3.50 d','+0.00 d','+0.01 d'.
- every .py member of the scratch archive compiles under 3.10.20 -I: "compiled 38 python members of 58", rc 0.

### Lockstep (REBUILD NEEDED, expected red)
`PYTHONPATH=wt/B6/src:… pytest -p whereami tests/lodestar/test_lodestar_pyz.py::test_committed_pyz_is_byte_identical_to_a_fresh_build ::test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim -q -p no:cacheprovider -s`
-> rc 1 "2 failed in 0.21s", each naming EXACTLY onepager.py, onepager_compare.py, schedule_slack.py,
lodestar_studio.py (logs/lockstep.txt). (The archive's end-to-end tests were not run: they launch the stale
committed pyz; my 3.10 probe ran the members from a fresh scratch build instead.)

### Browser header pins (tests/lodestar/test_lodestar_studio_browser.py), run ALONE with a scratch port guard
(plugins/vports.py: re-binds before listen while the OS hands back 8797-8813 / 47931; prints every port bound)
`PYTHONPATH=<src>:plugins pytest -p whereami -p vports "…::test_the_compare_drawer_shows_the_change_log_wrapped_and_readable" "…::test_the_data_drawer_opens_shows_the_rows_and_survives_a_change" -q -p no:cacheprovider -s`
- pristine: rc 0 "5 passed in 3.02s" (ports 43427 37519 40909 33629 45255) (logs/browser_before.txt)
- B6:       rc 0 "5 passed in 3.56s" (ports 34621 38297 43675 42395 40313) (logs/browser_after.txt)

### More mutants (run 2) — the two tests whose pristine red was only a missing column, attacked on their OWN rule
| MV-L | the change = difference of the two SHOWN values (computed from MINUTES: driving_slack re-run, rounded once) | KILLED 4; the rule's own test red BY ASSERTION at :675 `(0.0, 0.01, 0.0) == (0.0, 0.01, 0.01)`, SSI law-2 :404 "AssertionError: 5767" (the extras test's red is a TypeError of my mutant's cache — not counted) |
| MV-M | a change of slack ALONE is no change-log entry (a slack change marks the row slipped) | KILLED 1: test_a_change_of_slack_alone_is_not_a_change_log_entry at :658 "AssertionError: 1" |
(`cd B6-verify/mut && python3 -I run_mutants.py MV-L_change_from_minutes MV-M_slack_change_makes_a_log_entry`,
logs/mutants_run2.txt; reasons via `--tb=line`.) TOTAL: 13 mutants, 10 KILLED by name, 3 SURVIVED (MV-G, MV-H, MV-I).

### The slide does not move ("WITHOUT touching the layout's output") — probes/layout_probe.py
SCHEDULE pairs (B2/B3 are in both trees): 2 pairs (a chain; one with negative and missing slack) x switch off/on x
window none/3-2..3-3, a field selected, through `onepager_compare_layout` / `onepager_layout` + the JSON both painters
read, and the SSI pair's compare layout: `python layout_probe.py wt/pristine/src wt/B6` vs `… wt/B6/src wt/B6` ->
17 digests, **0 differ**. TEETH: MV-M's copy -> 5 of 17 differ.

### Provenance of what was measured
- Worktree fingerprint at the end: `git -C wt/B6 diff | sha256sum` 109efefb3426b4ca ("4 files changed, 313 insertions(+),
  38 deletions(-)"); test file sha256 81236e0fcece3caf; HEAD bc5728d4; status unchanged (4 M + 1 ??, ignored caches only).
- The builder's last edit is 11:29:36Z (mtime of onepager_compare.py); every run above is 11:54Z or later.

### Wide run (43 files, B6 src) — every file the plan's B6 rows and the 4 touched modules reach
`cd wt/B6 && PYTHONPATH=wt/B6/src:B6-verify/plugins python -u -m pytest -p whereami -p vports $(cat logs/wide_run_files.txt) -q -p no:cacheprovider -s --tb=short -rf`
-> rc 0 "1774 passed, 4 skipped, 9 xfailed in 511.42s (0:08:31)" (logs/wide_B6.txt); vports: every LodestarServer port
outside 8797-8813 / 47931.
- NOT run (6 of logs/wide_files.txt): tests/lodestar/test_lodestar_pyz.py (the lockstep: run apart, red as declared),
  tests/lodestar/test_lodestar_server.py (launches the committed, stale archive), tests/reports/test_pdf_export.py and
  tests/reports/test_pptx_libreoffice_interop.py (slide/PDF painters B6 does not write into; the slide is proven
  unmoved below), tests/guards/test_intake_manifest.py (git intake, not B6's), tests/reports/page_space_oracle.py
  (a helper, not a test module).
- The 4 skips, reasons captured by re-runs: (i) test_onepager_date_runs.py::test_switch_off_is_the_pristine_checkout
  (LODESTAR_PRISTINE_SRC unset); (ii)-(iv) tests/web/test_axis_titles.py :289 "got empty parameter set for (name)",
  :310 gantt.js and path.js "SVG present but not an axis — see INCIDENTAL_SVG" (by design). python3.10 IS on PATH
  (/root/.local/bin/python3.10), so the date-runs 3.10 test ran in the wide run.
  `… pytest -p whereami -p vports tests/reports/test_onepager_links.py tests/reports/test_onepager_links_resume.py tests/web/test_axis_titles.py -q -p no:cacheprovider -s --tb=short -rfs`
  -> rc 0 "130 passed, 3 skipped in 19.14s" (logs/skips_probe.txt).
- The gated date-runs proofs, OPENED:
  `LODESTAR_PRISTINE_SRC=wt/pristine/src LODESTAR_PYTHON310=<uv cpython-3.10.20> PYTHONPATH=wt/B6/src:plugins python -u -m pytest -p whereami -p vports tests/reports/test_onepager_date_runs.py -q -p no:cacheprovider -s --tb=short -rfs`
  -> rc 0 "93 passed in 218.94s", NO skip (logs/date_runs_envgated.txt): the 648-slide switch-off population laid out by
  B6 equals the pristine tree's, laid out in a process of its own, and the pinned 2.2 digest; ten slides lay out
  identically under 3.10.20. (Corroborates the layout probe: B6 does not move the slide.)

### The 3 survivors attacked across EVERY extras-touching test file (try to refute "survivor")
grep -rlE "extras|extra field|extra_field" tests/ --include=*.py -> the One-Pager users are test_lodestar_schedule,
test_onepager_schedule_model, test_onepager_schedule_tables, test_schedule_read (the rest use "extras" in another sense).
`PYTHONPATH=mut/<id>/src:plugins python -u -m pytest -p whereami -p vports <MUST-HOLD 10> tests/reports/test_onepager_schedule_tables.py tests/reports/test_schedule_read.py -q -p no:cacheprovider -s --tb=no -rf`
- MV-G: rc 0 "600 passed in 82.06s"; MV-H: rc 0 "600 passed in 74.39s"; MV-I: rc 0 "600 passed in 73.73s"
  (logs/survivor_wide_*.txt; whereami = each mutant copy; vports 28 ports each, none forbidden).
  -> NOT refuted: they survive the stage's tests AND every extras-touching file. Why (read, then confirmed by the runs):
  the fixture stores BOTH Text2 and Text3 on every task (tests/reports/test_onepager_schedule_tables.py:201), so no
  selected field is ever empty; the only two-field selection is (PHASE …734, STAGE …737) (:733) = key order.

### Run 3 mutants (mut/run_mutants3.py: the mixed-pair and day-length clauses) — `python3 run_mutants3.py <ids>`
| MV-N | G39 mixed pair: a schedule PRIOR beside an Excel CURRENT keeps the state (has_slack reads the current only) | KILLED 1: test_they_are_filled_with_the_switch_off_and_absent_with_no_target :526 AssertionError (no slack headers) |
| MV-P | G35: across two day lengths the change is NOT computed (computed anyway) | KILLED 1: test_across_two_day_lengths_… :698 AssertionError `(…, 0.0) == (…, None)` |
| MV-Q | task 6 mixed pair: the Excel side keeps its row column (shared tableset drops both) | KILLED 1: test_a_schedules_tables_carry_no_row_column_… :807 AssertionError ('Current row',) |
| MV-R | the same in the drawer + change log | KILLED 1: same test :810 AssertionError ('Current row',) |
(logs/mutants_run3.txt, reasons logs/mutants_run3_reasons.txt via `--tb=line`.)
TOTAL: 17 mutants — 14 KILLED by name at a behavioural assertion, 3 SURVIVED (MV-G, MV-H, MV-I).

### Premise P4 and G35's duration extras (probes, executed on both trees)
- probes/p4_probe.py: the shared Compare tableset's complete cells on pristine AND B6 = {'1': ('no','yes'), '2':
  ('yes','no'), '3': ('no','no'), '4': (None,'no')} — the builder's P4 holds; the pristine red at :828 is the Timeline
  DRAWER ("—" for a 100 % task), which B6 fixes via item_done.
- probes/g35_duration_probe.py (ruling 14: keep 2 decimals): a std:Duration extra, 900 min -> '1.88 d', 500 -> '1.04 d',
  passes VERBATIM to the Compare tableset ('Prior Duration','Current Duration') = ('1.88 d','1.04 d'), the Timeline
  tableset ('1.04 d') and the drawer; a task storing none -> None (no cell). Pristine: no extras columns at all.
  (logs/g35_pristine.txt, logs/g35_B6.txt)

### G50 — which rows and sentences leave is unchanged (probes/g50_rows_probe.py)
Schedule pairs (chain with a target; chain without; the SSI pair, target 152) x window none / set (SSI window
2024-10-18..2025-06-16, rows left OFF), through compare_workbook / onepager_workbook (each table's title, row count,
Unique ID column, the Notes sentences) and both drawers' row counts:
`python g50_rows_probe.py wt/pristine/src wt/B6` vs `… wt/B6/src wt/B6` -> 25 facets, **0 differ** (logs/g50_rows_*.json).
TEETH: MV-M's copy -> 2 of 25 differ (the SSI compare workbook's change log, window on and off).

### (9) The operator flags — built only as their SAFE defaults (CONTRACT rulings 12, 13, 14)
- G38 (default stands): a target set -> the three columns FILLED whatever the switch: the named test is green (red on
  pristine :488); window probe and probe310 with the switch OFF show the cells filled. The switch still governs only
  the painting: layout probe 0/17 differ across switch on/off; the 648-slide switch-off population equals pristine.
  Neither alternative (export always draws; name only while shown) is built.
- G39 (default stands): no target -> no column (MV-A killed); a mixed pair keeps the state in its schedule (MV-N killed).
- G41 (default stands): layout-only; B6 has no layout hunk; the slide is unmoved (layout probe, date-runs pristine proof).
- G49 (default stands): B6 builds NO target-name column; the undrawn target's sentinel name is in 0 of 4 workbooks,
  switch on and off (census; its control finds a selected field's sentinel); target_name held "".
- G50 (default stands): no hunk in any left-off code (onepager.py hunks only in onepager_tableset; pptx.py untouched);
  rows and sentences that leave are identical to pristine (G50 probe 0/25; teeth 2/25).
- G51 (ruled (a)): select() is not in B6's files; B6's diff adds no path that draws task 0. Not B6's scope (B2's).
- G35 duration veto (ruled: keep 2 decimals, no veto): duration extras shown verbatim at 2 dp ('1.88 d').
=> SAFE defaults only. Nothing of an open alternative is built.

### Process observations (NOT B6 defects; for the lead)
- tests/reports/test_onepager_links_resume.py `served` fixture (:667-704) has uvicorn LISTEN on an OS ephemeral port
  (`_free_port`: bind port 0) that my guard (LodestarServer only) does not reach. It ran twice (wide run, skip re-run).
  ip_local_port_range = 32768-60999: 8797-8813 cannot be handed out, 47931 can (~1/28,232 per bind). The port was not
  recorded; `ss -ltn` now shows no listener on a forbidden port. The same for my two MUST-HOLD runs (before/after) of
  tests/lodestar/test_lodestar_studio_api.py, which ran before the guard existed (later guarded runs: 28 ports each, none
  forbidden).
- G34 says the target's NAME and each side's DAY and REFUSAL KIND "fill their table columns (the drawers' included)";
  the brief (task 2) and plan §B6 name only the three slack columns, and no such columns exist on wt/B6 (the builder's
  own open issue). A scope question for the lead — not a defect against B6's brief. UNVERIFIED where they belong.
- G48's "row N" wording in a schedule document's window / compare notes: B11's.
- The test file's docstring/claims were read as testimony; every claim above was executed.

## VERDICT: PASS-WITH-ISSUES
Every check (1)-(9) holds EXCEPT check (4)'s rule "a survivor is a DEFECT": 3 of my 17 mutants survive the stage's tests
and every extras-touching test file — tests/reports/test_onepager_schedule_tables.py does not pin three brief-named
extras rules (selection order; missing -> EMPTY cell in Excel; missing -> em dash in the drawer). The product code on
wt/B6 behaves correctly on all three (extras_probe); a regression of any would pass the stage's gate.
