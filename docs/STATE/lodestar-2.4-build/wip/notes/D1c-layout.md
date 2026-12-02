# D1c-layout — stage notes (ruling 5 / G2 placement, the name-by-its-own-item fix, the G20 layout field)

Agent label "D1c-layout" (wf_0ab4f5c1-bfa). Started 2026-12-02 (date -u at start below). No predecessor notes existed.
Worktree S/wt-dates (branch wip/dates-2-4). Pristine S/wt-pristine. S = the scratchpad.
Scratch: S/build/D1c-layout/ (probes, logs).

## Status
- [done] steps 0-9 (see below). Nothing in progress.

## G20 FIELD NAME (05:03Z, date -u) — AGREED with D1c-paint's proposal (D1c-paint.md, 05:06Z)
    date_runs: bool = False   # top-level, on BOTH Layout and CompareLayout (asdict -> JSON key "date_runs")
Set by the two build functions to onepager.DATE_RUNS at build time (True with the switch on, False off).
Listed in ADDED_2_4 (appended LAST, after start_w / finish_w), so a switch-off digest strips it.
Status: LANDED (05:31Z; onepager.py final sha256 cdd3368dcff0a99c, onepager_compare.py 79ac8474d7c2abc6).

## Step 1 — my own census instrument (05:05-05:12Z): build/D1c-layout/census.py
`PYTHONPATH=<tree>/src [CENSUS_TESTS=<tests dir>] python -B census.py <tree> on|off <out.json> plex,arial,carlito`
(1) G2 placement of every bar that draws no runs (right / left / inside / own line); (2) the oracle's
judge with every label + date run RE-BOXED in a face from its anchor (plex = model; arial = Helvetica
table; carlito = PIL/FreeType of Carlito-Regular/Bold), counting label_not_by_own_shape.
- wt-dates AS FOUND (census-on-start.json/.log, 83.7 s): Timeline G2 363 = left 332 / right 26 / own 5;
  Compare G2 662 = left 252 / right 263 / own 146 / INSIDE 1 (compare-161 'Safety (2/25/28 – 7/28/28)')
  -> REPRODUCES the attack's population G2 count exactly. Whose, arial: Timeline 5 (056 item 0, 125
  item 77, 238 item 16, 251 item 16, 282 item 44), Compare 1 (253 item 2); plex 0; carlito 0.
  vs the browser Arial census (P2): 238/251/282/253 reproduced; compare-084 NOT (table margin
  ~0.1 pt, as P2 found); 056 + 125 are table-only.
- wt-pristine src judged by the 2.4 oracle (census-pristine.log, CENSUS_TESTS=wt-dates/tests): arial
  whose = 1, timeline-056 item 0 — a MILESTONE's 2.2 label, flagged on PRISTINE too => pre-existing,
  not the dates' (the browser Arial census passes it on main and now). Reported, not chased.
- MECHANISM (probe_item.py on the witnesses; all neighbours on the SAME row): the name stands
  LABEL_GAP beyond its outside date's RESERVED cell (widest face = Plex for digits); in Helvetica the
  date's ink is shorter by the cell's slack (0.044 em per digit + 0.105 em per slash, ~0.45 em),
  so the run (name + its check/tag) stands 3 + slack from its own date ink, while the next item
  packed 4 pt beyond the name's reserved end stands 4 + (the name's own slack) away. timeline-238:
  'COMMUNICATIONS' caps (Helvetica IS its widest face: name slack 0), date slack 6.02 -> 9.02 vs 4.2.

## Step 2 — PLAN (05:16Z) and its QC-3 attack (qc3_a1_a3.py, run on wt-dates as found)
P1 G20: `Layout.date_runs` / `CompareLayout.date_runs: bool = False` (last field), set to DATE_RUNS by both
   builders; ADDED_2_4 = the ten item names + "date_runs", with the split named in the module
   (ADDED_2_4_ITEMS = the ten, ADDED_2_4_SLIDE = ("date_runs",)); digests strip both levels.
P2 ruling 5: `place_label(..., inside=True)`; False skips steps 0 and 3 (never inside the bar). Both
   packers' fallback passes inside=False exactly when DATE_RUNS is on and the row has a bar (place_runs
   answered None) -> beside (right, left, gap: 2.2's order) else rows of its own.
P3 name air: `name_air(name, date, pt, tag_far)` = max over LABEL_FACES of (date cell slack - the name's own
   slack; 0 credit when a tag ends the run) — the run then stands >= 1 pt further from anything not its
   own than from its own date's ink, in every face the layout sizes for. place_runs: the extent grows by
   it where the name ENDS the extent beyond an outside date; in a ghost's gap the ghost is held
   LABEL_GAP + 1 + air off (the gap's ghost end shifted by the shortfall against max(GHOST_CLEAR, pt)).
Assumptions attacked BEFORE the first edit:
 A1 compare-161's inside G2 label comes from place_label step 3 after place_runs refused a finish date
    inside across the row's low connector — SURVIVED (executed): place_runs -> None (finish inside
    799.58..815.12 under the shaft 763.78..817.12), fallback -> inside True at 669.755 (clear of the shaft).
 A3 the slack formula predicts the witnesses' distances — SURVIVED: predicted own 9.02 / 4.98 / 5.37 /
    5.15 / 7.35 vs census 9.0 / 5.0 / 5.4 / 5.1 / 7.4 (timeline 238 / 251 / 282 / 125, compare 253);
    neighbour >= 4 + name slack (0.00..0.05) vs census 4.2 / 4.6 / 4.7 / 4.7 / 6.9.
 A2 (only compare-161's G2 placement moves), A4 (0 whose faults after, table AND browser Arial), A5 (the
    air's cost is small), A6 (no adjacent-row shape causes one), A7 (switch off = main) — to be MEASURED
    after the build; A8 no test pins the layout's top-level key set — grep: none outside my module and
    test_onepager_window.py (layout tests).

## Step 3 — tests first (05:20-05:31Z): tests/reports/test_onepager_date_runs.py (backup of the start:
build/D1c-layout/test_onepager_date_runs.before.py). NEW: G20 field tests (3), name_air / tag / gap unit
tests (3, hand-derived), ruling-5 unit + compare-161 witness, F5 witnesses x5 (timeline 238/251/282,
compare 253/084), checker rules (ruling 5 gated on the slide's date_runs; whose-name per face in
Plex + Helvetica with the 1-pt margin beyond an outside date), 2 BREAK twins + a switch-off negative,
AT_LEAST +3. PINS MOVED (by name): test_the_name_goes_right_of_the_finish_date_first ext1 445.66+19.59
-> +4.16 (the name's air); test_the_name_goes_left_of_the_start_date_when_the_right_has_no_room ext0
810.34-91.56 -> -2.88.
RED on the unchanged product (05:27Z, `pytest tests/reports/test_onepager_date_runs.py`, log
red-before-product.log): 47 failed, 44 passed, 1 skipped — the API names absent (ADDED_2_4_ITEMS / _SLIDE,
name_air, inside=, Layout.date_runs), and BY CLAIM: the two moved pins (465.25 != 469.41; 718.78 !=
715.90), the tag (487.25 != 491.55), the gap (not inside), compare-161 (assert not True: INSIDE), the
5 F5 witnesses (e.g. timeline-238 helvetica own 9.02, other 4.20).
CLAIM-RED with a shim (the old product + only the NAME ADDED_2_4_ITEMS supplied; build/D1c-layout/red-shim,
log red-shim.log, 05:31Z): 7 failed, 14 passed — the population checker "24 problem(s) on 21 slides"
(whose-name, Helvetica), the 5 witnesses, and the ruling-5 BREAK (the old layout has no date_runs field
to gate it on — G20); the Helvetica BREAK twin and the clean slide pass on the old product.

## Step 4 — the product change (05:31-05:46Z), onepager.py + onepager_compare.py (backups *.before.py)
- ADDED_2_4 split: ADDED_2_4_ITEMS (the ten), ADDED_2_4_SLIDE = ("date_runs",), ADDED_2_4 = both.
  `date_runs_on()` (the switch read at call time, for onepager_compare). `Layout.date_runs` /
  `CompareLayout.date_runs: bool = False` (last field), set by both builders. => G20 FIELD LANDED.
- `place_label(..., inside=True)`: False passes steps 0 and 3 over. Both packers' fallback:
  `inside=not (DATE_RUNS and bar is not None)` (ruling 5; 2.2's order otherwise).
- `name_air(name, date, pt, tag_far=False)` + place_runs: a name that ENDS the extent beyond an outside
  date adds the air there; in a ghost's gap the ghost end is shifted by max(0, LABEL_GAP + 1 + air -
  clear). First cut computed text widths uncached on every call: layout 6.8 s -> 10.8 s on 120 cases
  (timing.py, interleaved, src-before vs src). FIX: widths via the module's cached `_em(text,
  (face,))`, air computed lazily (only where used): 6.9 / 6.7 s -> 7.2 / 7.0 s (+4 %).
- GREEN (first cut, 05:32-05:36Z): whole module with pristine + 3.10: `92 passed in 234.31s` (green-1.log)
  — incl. switch_off_is_the_pristine_checkout (648 slides, ADDED_2_4 stripped at BOTH levels), the
  pinned 2.2 digest, the population checker (whose + ruling 5), the branch census, the 40,000-row fuzz.
  After the speed fix: fast subset `87 passed, 5 deselected` (05:46Z); whole module to be re-run.
- census-on-1 (first cut): Timeline G2 363 = left 332 / right 26 / own 5 (unchanged); Compare G2 662 =
  left 252 / right 263 / own 147 / INSIDE 0 (compare-161 -> its own line); bars with runs 6084 + 6074
  (unchanged). Whose (oracle, re-boxed): plex 0, carlito 0, arial 1 = timeline-056 item 0 (the 2.2
  MILESTONE label, on pristine too) — every F5 witness gone.

## Step 5 — the other layout test files (05:51-06:05Z)
- 28 tests/reports/test_onepager*.py (all but date_runs; incl. page_space + O's date_run_rules + painters
  + painters_render) ONCE: `4 failed, 1302 passed in 354.25s` (reports-1.log). The four, each mine:
  * test_onepager_label_ghost.py::test_mutation_a_diamond_packed_at_its_nominal_size_is_named_by_the_oracle
    and ::..._on_the_timeline_too[dates-at-the-bar]: "no list of the family names the mutation" — the
    name's air (1.57 pt for 'Before' at 4.2 pt) keeps the next diamond off; walk_ghost.py: NO day of
    100-599 shows it. FAMILIES MOVED BY NAME: the bar named NO_AIR_NAME = "lift tilt lift tilt" (its own
    Helvetica ink lacks more than its date's: air 0.0 -> packed exactly 4 pt off, the class); walk
    (walk_ghost2.py): Timeline named on day 231 only, Compare day 271 only, of 100-599, none dirty as
    built -> families 219-243 / 259-283 (were 172-196 / 204-228 with 'Before'). Switch-off cases unmoved.
    -> `3 passed` (the -k nominal set).
  * test_onepager_window.py::test_without_a_window_...: item checks -> ADDED_2_4_ITEMS, `_without_2_4`
    strips the slide's keys too, + `slide["date_runs"] is False`; the four 2.2 pins unmoved.
  * ::test_with_the_dates_at_the_bar_...: ON digests MOVED BY NAME ee1fbcb0…/03bb4fb1… -> e6ec9897…/
    752c773c… — ONLY the new key: with "date_runs" popped each equals the old pin (checked, True/True);
    _MOVED_2_4 unchanged (computed). -> window module `15 passed`.

## Step 6 — mutants of my product change (06:05-06:12Z): build/D1c-layout/mutants.py (scratch copy, one
exact replacement each, a named pytest selection; log in the transcript, summary here)
RED by name 12 of 13: N1 no air (7: the air unit test, the 5 witnesses, the right-of-finish pin); N2 the
air in Plex alone (the 5 witnesses); N3 a tag's run credited (the tag test); N4 the ghost not held off
(the gap test); N5 the air on the wrong end (left-of-start pin + timeline-238); R2 ruling 5 off on
Compare, R3 step 3 ignores inside=False, R4 step 0 ignores it, R5 ruling 5 with the switch off (the
witness / unit tests); G1 Timeline slide never says date_runs, G2 Compare says it with the switch off,
G3 ADDED_2_4 forgets the slide's key (G20 tests + the window pins).
NOT RED: R1 (ruling 5 not applied on the TIMELINE packer) — an EQUIVALENT mutant on reachable inputs:
2.2's label holds both dates and more, so a bar that holds it inside holds its dates inside too (and a
check on a date leaves no room for the longer label). Probe: 18,838 Timeline-shaped refused rows of
200,000 seeded: 2.2's fallback inside 0. Population: Timeline G2 inside 0 (attack + my census). PINNED
as NEW test ..::test_ruling_5_has_nothing_to_move_on_a_timeline_row_2_2_never_set_such_a_label_inside
(40,000-row seed, >= 3000 refused) — GREEN; RED under a mutant that makes place_runs refuse every bar
('Static Readiness the (9/8/30 – 10/3/29)' inside). The Timeline's inside=False stays (the ruling is
both slides'), its proof is that test.

## Step 7 — the rest of the proofs (06:06-06:15Z)
- non-browser tests/web/test_onepager*.py + tests/lodestar/test_lodestar_*.py ONCE: `2 failed, 488 passed
  in 104.75s` (web-lodestar-1.log) — the two EXPECTED archive lockstep reds of test_lodestar_pyz.py
  (::test_committed_pyz_is_byte_identical_to_a_fresh_build, ::test_members_are_exactly_the_allowlist_
  and_each_is_its_source_verbatim; the archive is not mine to rebuild). Nothing else.
- ORACLE, switch OFF (stage R's probe_oracle.py + compare_verdicts.py; verdict-off.json vs R's
  verdict-pristine.json = the pristine code under the pristine oracle): 648 / 648 slides, faults 0 / 0,
  advisories 708 / 708, text boxes 73,895 / 73,895, slides that differ 0 — EQUAL TO MAIN.
- ORACLE, switch ON (verdict-on.json): FAULTS none on 648 slides; advisories 719 (label_on_own_glyph
  120, link_head_on_text 30, link_shaft_on_text 517, link_tag_on_glyph 18, link_tag_on_text 32,
  today_line_on_link_tag 2; R's before my change: 121 / 30 / 517 / 17 / 32 / 2); date-run texts 12,158 x 2.
  (tests/reports/test_onepager_page_space.py + test_onepager_date_run_rules.py were green in the 28-file
  run above.)
- Python 3.10.20 (/root/.local/bin/python3.10 -I): both modules import from the worktree; DATE_RUNS True,
  ADDED_2_4 11 names, ADDED_2_4_SLIDE ('date_runs',), date_runs_on() True, Layout / CompareLayout last
  field date_runs, name_air('Test', 12/5/26, 10) 4.16 (tag_far 4.30), place_runs ext1 469.41, place_label
  inside=False -> a line of its own. (The module's own 3.10 replay test is green in green-2.log.)
- STATICS: ruff check + ruff format --check on my 5 files clean; bandit -q on the two modules exit 0;
  `python -m mypy src/` (strict, the worktree's 190 files as they stand) Success.

## Step 8 — the browser census, once, at the end (06:12-06:21Z; one browser at a time)
- GREEN on the worktree (my final onepager.py cdd3368d / onepager_compare.py 79ac8474; D1c-paint's final
  painters): `PYTHONPATH=wt-dates/src pytest tests/web/test_onepager_page_space_browser.py
  tests/lodestar/test_lodestar_page_space_browser.py -k no_painted_slide_of_the_population` -> `6 passed,
  77 deselected in 385.95s`: POLARIS2 [timeline-shipped] [timeline-arial] [compare-shipped]
  [compare-arial], LODESTAR [timeline] [compare] (census-browser.log).
- RED CONTROL (06:18-06:21Z): the same Arial cases with PYTHONPATH=build/D1c-layout/src-before (the
  worktree's src with ONLY my two modules as found — `diff -rq` names exactly onepager.py and
  onepager_compare.py): `2 failed` — [timeline-arial] 3 faults (238 'COMMUNICATIONS' 5.3 vs 9.0,
  251 4.8 vs 5.0, 282 4.8 ...), [compare-arial] 2 (084 6.1 vs 6.2, 253 6.9 vs 7.4) = P2-F1 exactly
  (census-browser-red.log). The name's air is what turns them green.

## Step 9 — final run of my test files (06:21-06:25Z) and the end state
- `LODESTAR_PRISTINE_SRC=wt-pristine/src LODESTAR_PYTHON310=/root/.local/bin/python3.10 PYTHONPATH=wt-dates/src
  pytest tests/reports/test_onepager_date_runs.py tests/reports/test_onepager_label_ghost.py
  tests/reports/test_onepager_window.py` -> `140 passed in 217.84s`, no skip (final-own.log).
- `ruff check .` (whole tree) All checks passed; `ruff format --check .` 1454 files already formatted.
- END hashes (sha256[:16]): onepager.py cdd3368dcff0a99c, onepager_compare.py 79ac8474d7c2abc6,
  test_onepager_date_runs.py f777cb3f230929e9, test_onepager_label_ghost.py c1190f5e86ddfa7c,
  test_onepager_window.py 8848ec82b4287cec (hashes-end.txt). lodestar/LODESTAR.pyz NOT rebuilt.

## MEASURED (build/D1/measure.py + compare.py, the whole seeded population; built-d1c-2.json)
| | 2.2 (base) | D1 as L built it | D1c (now) |
|---|---|---|---|
| rows in all | 16,813 | 16,612 | 16,637 (Timeline 7,649, Compare 8,988) |
| median / mean label size | 8.72 / 9.03 pt | 9.14 / 9.22 | 9.14 / 9.22 |
| slides at the 14-pt cap / below 5.0 pt / at EMERGENCY | 195 / 126 / 64 | 210 / 121 / 65 | 209 / 122 / 65 |
| slides with rows left off / rows left off | 36 / 682 | 37 / 678 | 37 / 678 |
| bars with three runs / G2 | — / — | 12,158 / 1,025 | 12,158 / 1,025 |
L -> D1c: rows +25 (Timeline +11, Compare +14) on 28 slides (25 grew, 3 shrank); label smaller on 10 slides
(worst -0.66 pt), larger on none; rows left off unchanged; first-fit unchanged otherwise.
G2 PLACEMENT (ruling 5; census.py): Timeline 363 = left 332 / right 26 / own line 5 (inside 0, as before);
Compare 662 = left 252 / right 263 / own line 147 / inside 0 (was 146 + 1 inside: compare-161 'Safety').
WHOSE NAME (oracle re-boxed): plex 0, carlito 0, arial 1 (timeline-056 item 0: a MILESTONE's 2.2 label,
flagged on PRISTINE too); every F5 / P2-F1 witness gone. Browser census 6 / 6 green (POLARIS2 shipped +
Arial, LODESTAR), Arial red on src-before.

## STAGE D1c-layout — WHOLE (06:25Z, date -u): DONE. Nothing in progress. Nothing committed (the lead commits).
FILES CHANGED: src/schedule_forensics/reports/onepager.py, src/schedule_forensics/reports/onepager_compare.py,
tests/reports/test_onepager_date_runs.py, tests/reports/test_onepager_window.py,
tests/reports/test_onepager_label_ghost.py.
DEVIATIONS: (1) ADDED_2_4 = 11 names with a named split (ADDED_2_4_ITEMS, ADDED_2_4_SLIDE) and
date_runs_on(); (2) the NAME'S AIR is an extent rule beyond "first-fit unchanged" (as DATE_AIR was): its
cost above; in a ghost's gap the ghost is held LABEL_GAP + 1 + air off where that exceeds max(GHOST_CLEAR,
pt); (3) the label_ghost witness families now use a zero-air name ("lift tilt lift tilt"); (4) my module's
checker holds a 1-pt whose-name margin beyond an outside date (Plex + Helvetica, same-row shapes) —
stricter than the oracle's "not nearer".
UNVERIFIED: real Calibri / PowerPoint / Acrobat (the air is computed over LABEL_FACES = Plex + Helvetica;
Carlito census by PIL without kerning: 0; the browser's shipped face here is Carlito: green); the PDF
export's own whose count under the oracle's semantics (not parsed by me); windowed slides (hand-built
tests only); a neighbour on ANOTHER row at the name's height (the oracle census finds none; my checker
counts same-row shapes only).
