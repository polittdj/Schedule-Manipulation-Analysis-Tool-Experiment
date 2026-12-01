# LODESTAR 2.3 — stage S0a (oracle-page) — notes

Role O (the instruments' author). Files owned: `tests/reports/page_space_oracle.py`,
`tests/reports/test_onepager_page_space.py` (+ the oracle's call sites in other test files).

- Started: Tue Dec  1 18:07:24 UTC 2026 (`date -u`)
- Branch: `claude/lodestar-app-updates-q4xos3`, HEAD at start `d70eb7d8`
- Earlier attempt at this stage: NONE (`git log --oneline --grep "LODESTAR 2.3 S0a"` -> empty;
  no `build23/S0a.md`; `docs/STATE/lodestar-2.3-build/` did not exist).

## Log

### 18:07–18:15 reading (QC-2)
- Read the WHOLE contract draft (1,051 lines; RULINGS last, then AMENDMENTS), `tests/reports/page_space_oracle.py`
  (1,091 lines), `test_onepager_page_space.py` (923), `page_space_population.py` (508), `page_space_painters.py` (619),
  the attack's `attack23/G2-geometry.md` and its probes `page_patch.py`, `pb3_rules.py`, `pb2_omit.py`,
  `pb_population.py`, `pb4_headx1.py`, `pa_naive.py` (testimony — every number re-measured below).
- `git diff --stat 88fd0cf8 HEAD` = the contract draft only: the working tree's `src/` and `tests/` ARE pristine 2.2.
- Pristine copy: `scratchpad/pristine23` (`git archive 88fd0cf8 | tar -x`).

### BEFORE runtime of tests/reports/test_onepager_page_space.py (pristine copy, 4 CPUs)
`cd scratchpad/pristine23 && time env PYTHONPATH=$PWD/src PYTHONDONTWRITEBYTECODE=1 python -m pytest tests/reports/test_onepager_page_space.py -q -p no:cacheprovider --durations=5`
-> **87 passed in 60.32 s** (wall 61.25 s; the population fixture's setup is 57.42 s of it = 648 slides built and judged).

### 18:15–18:25 the population, dumped once per page patch (probes in `scratchpad/build23/S0a/probes/`)
- `census_globals.py <tree>` (AST, pristine): **13 page-dependent module globals** — op.W, op.H, op.X1, op.HEAD_X1,
  op.LEGEND_Y0, op.LANES_Y1, op.LEGEND_FLOOR; oc.W, oc.H, oc.LANES_Y1, oc.X1, oc.SUMMARY_X0, oc.SUMMARY_X1 —
  **11 read by a function, 2 dead** (op.LANES_Y1, oc.LANES_Y1: no function loads them). Same count as the attack's.
- `page_patch23.py` — my own in-memory patch (values from the contract's A2 formulas + the modules' page-independent
  constants); `dump_pop.py <tree> <mode> <out>` builds the 648 cases through `pop.build` under a patch and dumps
  `dataclasses.asdict(layout)` + the case's expectation + the tree's own (2.2) oracle verdict on the LIVE object;
  `judge_dump.py <oracle.py> <dump> <asked>` judges a dump with an oracle loaded from a file (2.2's or mine).
  A build of the population is ~40–60 s; judging a dump is 4.5 s — so the oracle is iterated on dumps.
- `survey.py dumps/16x9.jsonl.gz` (pristine, 648): every slide emits `w h lane_col_x0 lane_col_x1 x0 x1 year_y0 year_y1
  mon_y1 lanes_y0 lanes_y1 legend_y0 legend_pt month_pt title_pt title_y sub_pt sub_y title_lines subtitle_lines
  label_pt bar_h ms row_h today_gaps` (Compare also `summary_x0 summary_x1 summaries arrow_head`); every link `tag_pt`
  (160/160); every year band `label_x` (8 of 1,831 are None). MEASURED zone facts, 648/648:
  `w - right == 16.0`; Compare `(summary_x0 - x1, summary_x1 - summary_x0) == (5.0, 118.0)` 324/324;
  `legend_y0 - lanes_y1 == 7.5`; `lanes_y1 == last band's y1`; legend of 1–2 rows: `legend_y0 == h - 36` (553 slides);
  3–8 rows: rule higher, lowest legend ink exactly `h - 17.5` (95 slides).

### 18:25–18:32 the oracle (first cut) and its first verdicts on the dumps
Design decisions (each from the contract, not from the layout's code):
- `Expect.page` = `(w, h)`, keyword-only and REQUIRED (no default: `Expect(...)` without it is a TypeError).
- `oracle.PAGES = {"16x9": (960, 540), "11x17": (1224, 792)}` — what an ask is compared with; the ONLY place a page
  dimension is written in the oracle.
- `REQUIRED` (18 top-level fields; + `summary_x0`/`summary_x1` on a Compare; + `links[i].tag_pt`): no default.
  `scene()` raises `FieldMissing`; `faults()` reports `field_missing` by field and judges nothing else.
- R2–R6 read the layout's FIELDS kept in the `Scene`, never a measured box (a painter's proof gets the same verdict).
- R5 is ONE-SIDED and derived from the caption (`legend_y0 - lanes_y1 <= CAPTION_PT + 2.0`), not `== 7.5`: S2i's
  seam list moves `CAPTION_ZONE`, and "short of" is the fault the rule is named for.
- R6: an unforced line break (the next word still fits the zone in every painter's face and scale), a word broken
  although a line holds it whole, a one-line title under 15 pt that fits a point larger.

Commands (cwd = repo; O22 = `scratchpad/pristine23/tests/reports/page_space_oracle.py`, NEW = the working tree's):
- `python probes/judge_dump.py NEW dumps/16x9.jsonl.gz 16x9` -> **0 of 648 accused** (GREEN, pristine 16:9).
- `python probes/judge_dump.py O22 dumps/naive.jsonl.gz 11x17` -> 0 of 648 (the 2.2 oracle is BLIND: the attack's number).
- `python probes/judge_dump.py NEW dumps/naive.jsonl.gz 11x17` -> **648 of 648 named**: Timeline 324 by
  `content_right` + `legend_not_at_foot`; Compare 324 by `page_not_asked`. (RED, W and H only, in memory.)
- `python probes/judge_dump.py NEW dumps/naive.jsonl.gz 16x9` -> 324 Timelines named (+`page_not_asked`), 0 Compares:
  a Compare that stayed 960 x 540 IS a right 16:9 slide — only the ask can name it.
- `python probes/judge_dump.py NEW dumps/full.jsonl.gz 11x17` -> **0 of 648 accused** (GREEN, the 13-global patch).
- every run: the verdict on the 26 kinds of the 2.2 oracle is identical to the 2.2 oracle's own on the live object
  (`differs_from_live_2_2_verdict_on_its_26_kinds: 0`).

### 18:32–18:36 every page constant left at 16:9, on the WHOLE population (the attack sampled 1 in 3)
`python probes/omit_matrix.py tests/reports/page_space_oracle.py <2.2 oracle> dumps --missed` (asked 11x17; a layout is
"changed" when its JSON differs from the 13-global patch's; `out/omit_matrix_v1.txt`):

| left at 16:9 | layouts changed (T + C) | accused by the new oracle | missed (changed, not accused) | false (accused, unchanged) | accused by 2.2's oracle | named by |
|---|---|---|---|---|---|---|
| op.W | 324 + 0 | 324 | 0 | 0 | 324 | `content_right` 324, `page_not_asked` 324 |
| op.H | 324 + 0 | 324 | 0 | 0 | 324 | `legend_not_at_foot` 324, `page_not_asked` 324 |
| op.X1 | 324 + 0 | 324 | 0 | 0 | **0** | `content_right` 324 |
| op.HEAD_X1 | 0 + 50 | 50 | 0 | 0 | **0** | `header_short_of_edge` 50 |
| op.LEGEND_Y0 | 324 + 324 | 648 | 0 | 0 | **1** | `legend_not_at_foot` 648 |
| op.LEGEND_FLOOR | 324 + 324 | 648 | 0 | 0 | **1** | `legend_not_at_foot` 648 |
| oc.W | 0 + 324 | 324 | 0 | 0 | 324 | `content_right` 324, `page_not_asked` 324 |
| oc.H | 0 + 324 | 324 | 0 | 0 | 324 | `legend_not_at_foot` 324, `page_not_asked` 324 |
| oc.X1 | 0 + 324 | 324 | 0 | 0 | **1** | `chart_meets_summary` 324 |
| oc.SUMMARY_X0 | 0 + 324 | 324 | 0 | 0 | 319 | `chart_meets_summary` 324 |
| oc.SUMMARY_X1 | 0 + 324 | 324 | 0 | 0 | 324 | `chart_meets_summary` 324, `content_right` 324 |
| op.LANES_Y1 | 0 + 0 | 0 | 0 | 0 | 0 | — dead: no function reads it |
| oc.LANES_Y1 | 0 + 0 | 0 | 0 | 0 | 0 | — dead |

**11 live constants (mine = the attack's count); each is named on EVERY slide it changes; no unchanged slide is accused.**
The five the 2.2 oracle cannot see (0 or 1 slide of 324–648): op.X1, op.HEAD_X1, op.LEGEND_Y0, op.LEGEND_FLOOR, oc.X1.
DIFFERS FROM THE CONTRACT'S TESTIMONY: `op.HEAD_X1` changes **50** Compare layouts of 648 (the attack: 7 of a
216-slide sample) — all 50 named by R6.

Second "only W and H" variant — the SOURCE LINE edited (`onepager.py:1306` -> `W, H = 1224.0, 792.0`) on a scratch copy
(`S0a/tree_whsrc`), so the constants DERIVED at import follow and the literals (944.0, 522.5) do not: both slides say
1224 x 792, the content ends 944, the legend's rule sits 449–515. `judge_dump.py` on `dumps/whsrc.jsonl.gz`, asked 11x17:
2.2 oracle 0 of 648; new oracle **648 of 648** (`content_right` 648, `legend_not_at_foot` 648).

### 18:36–18:40 the test file, the call sites, the AFTER runtime (first cut)
- `tests/reports/test_onepager_page_space.py`: the hand-built 16:9 slide gained `title_pt` / `sub_pt` (no longer
  supplied) and its caption strip became the real 7.5 pt (was 9.0: `lanes_y1` 495 -> 496.5 — R5 named my own twin).
  Two existing assertions RE-DERIVED with a dated comment: a legend entry at y 541 is also `legend_not_at_foot`; the
  "a title that wraps is whole" case wrapped "Program review", an unforced break R6 now names — it wraps a title the
  zone cannot hold.
- New: `clean_11x17()`, `clean_timeline()`; one test per rule (R1–R6) with red twins by name; `field_missing` for each
  of the 20 required fields x 5 ways of not stating it; the structural pin (no page number outside `PAGES`, no
  required field read with a fallback); the painter-size pins; the 11 x 17 population behind ONE skip line.
- Call sites: `page_space_population.py` (`expect(case, st, page)`, `build(case, page)` — sets
  `onepager_page_size` / `onepager_compare_page_size` on the session when a non-default page is asked),
  `test_onepager_layout_rules.py:60`, `test_onepager_legend_caption.py:115` (`page=PAGES["16x9"]`).
- AFTER (today's tree): `time python -m pytest tests/reports/test_onepager_page_space.py -q -p no:cacheprovider --durations=5`
  -> **214 passed, 68 skipped in 59.21 s** (wall 60.0 s). BEFORE: 87 passed in 60.32 s. The 68 skips are the ONE line
  `pytest.skip("LODESTAR 2.3: deleted by S1b when the session carries the page size")` in the fixture `found_11x17`.
- The five other files that hand layouts to the oracle: `python -m pytest tests/reports/test_onepager_layout_rules.py
  tests/reports/test_onepager_legend_caption.py tests/reports/test_onepager_label_ghost.py
  tests/reports/test_onepager_label_drop.py tests/reports/test_onepager_log_counts.py -q` -> 129 passed in 17.1 s.

### 18:40–18:50 RED FIRST, by test name (QC-1) — scratch trees only, the repository never mutated
`probes/mk_tree.sh <name> [base]` = a scratch tree (base's `src` + `tests` + `pyproject.toml`, default the pristine
88fd0cf8 copy) with the five instrument / call-site files of the working tree laid over it.
`probes/run_population_reds.sh` ran, one pytest at a time (logs in `S0a/out/`):

1. **Only the `W, H` source line changed** (`tree_whsrc` + instruments), the 16:9 population tests
   (`pytest tests/reports/test_onepager_page_space.py -k "population_has_this_fault or keeps_the or every_fault"`):
   **8 failed** — `test_no_slide_of_the_population_has_this_fault[timeline-page_not_asked]`, `[timeline-content_right]`,
   `[timeline-legend_not_at_foot]`, `[compare-page_not_asked]`, `[compare-content_right]`,
   `[compare-legend_not_at_foot]`, `test_every_slide_of_the_population_keeps_the_page[timeline]`, `[compare]`
   (61 passed, 68 skipped). On the pristine tree the same tests are green.
2. **Pristine + instruments, the ONE skip line deleted** (`diff` of the test file = that line, `170d169`), the 11 x 17
   population tests (`-k "11x17_page"`): **4 failed** —
   `test_no_slide_of_the_population_has_this_fault_on_the_11x17_page[timeline-page_not_asked]`,
   `[compare-page_not_asked]`, `test_every_slide_of_the_population_keeps_the_11x17_page[timeline]`, `[compare]`:
   "324 fault(s) on 324 of 324 slides: {'page_not_asked': 324}" for each slide kind = **648 of 648**
   ("the layout says 960 x 540; 1224 x 792 was asked for"). This is what S1b's deletion of the skip line meets if the
   seam does not read the session's page size.
3. **The same tree under `probes/s1_shim.py`** (a scratch-only pytest plugin standing in for S1a + S1b: when the
   session asks for 11x17 the seam is called under the 13-global patch): the WHOLE file, nothing skipped —
   **282 passed in 98.77 s** (wall 100.4 s; the 11 x 17 fixture's setup 38.6 s). So: **the file's runtime after S1b
   deletes the skip line is about 99 s** (60 s today).

### 18:50–19:00 the last additions, and every number re-run on the FINAL oracle
- Added after reading my own diff: (a) every swimlane's `name_pt`, every summary box's `pt` and — when a data date is
  drawn — `today_label_x` / `today_label_y` are required too (a text of no stated size was a box nothing wide, which
  overlaps nothing: a silent pass); (b) **R6 REFUSES a slide that carries `deck_marks`** (`header_short_of_edge
  [deck_marks]`): the room the marks reserve at the header's right edge is the widest form on ANY slide of the deck,
  which one slide cannot state — never judged against the whole width, never skipped (S0b supplies the edge);
  (c) the module docstring says exactly what is still read with a fallback (per-object x / y: 39 `_num(..., default)`
  reads, counted by AST); (d) `TITLE_FULL_PT` pinned to the layout's `TITLE_PT` by the painter-size test.
- `probes/judge_dump.py` on the FINAL oracle (`out/judge_final.txt`) — identical to the first cut:
  pristine 16:9 **0/648**; W,H in memory, asked 11x17: 2.2 oracle 0/648, new **648/648** (T 324 `content_right` +
  `legend_not_at_foot`, C 324 `page_not_asked`); W,H source line: 2.2 0/648, new **648/648**; 13-global patch
  **0/648**. `probes/omit_matrix.py` (`out/omit_matrix_final.txt`): the table above, unchanged.
- R6 on the forgotten header edge (`omit:op.HEAD_X1`, 50 changed Compare slides): 37 named by an unforced TITLE break,
  13 by the title's SIZE (and an unforced subtitle break on the same 13) — both halves of the rule have teeth on the
  population. One-line titles under 15 pt exist on correct slides (13 at 16:9, 45 under the 13-global patch): 0 accused.
- **Mutation, the new tests' own teeth** — `probes/mutants.py` on a scratch tree, ONE mutation at a time, the hand-built
  part of the file run (`out/mutants_final.txt`): **48 mutants, 48 red by test name, 0 holes.** Each rule switched off
  or weakened (R1 off / width only; R2 off / short-only / reading x1 on a Compare; R3 column off / gap-only / boxes
  off; R4 each of its three branches off, "any rule above its place passes", the 16:9 literal; R5 off / 30 pt of air;
  R6 breaks off / words off / size off / subtitle not judged / the 16:9 zone / one face; the page rules never run);
  each default put back (`w` 960, `h` 540, a zero page, 14 / 108, `title_pt` 15, `label_pt` 0, `legend_y0` h,
  `tag_pt` 5, `name_pt` 0, a box's `pt` 0, the caption's place 0; missing fields not raised; a string taken for a
  number); `Expect.page` given a default / made positional; a Compare told by `summaries` alone; the oracle's copies
  moved (caption 7 pt, summary head 7 pt, subtitle scale 1.0, title's full size 14); a page literal in a rule; a
  wrong 11x17; the population's `build` ignoring the page / setting the other page's attribute / `expect` ignoring it.
- FINAL, today's tree: `time python -m pytest tests/reports/test_onepager_page_space.py -q -p no:cacheprovider --durations=5`
  -> **225 passed, 68 skipped in 60.16 s** (wall 61.0 s).
- The files my change can reach, by name: `tests/reports/test_onepager_layout_rules.py`, `test_onepager_legend_caption.py`,
  `test_onepager_label_ghost.py`, `test_onepager_label_drop.py`, `test_onepager_log_counts.py`,
  `test_onepager_painters.py` -> 190 passed in 78.7 s; `tests/reports/test_onepager_painters_render.py` -> 33 passed
  in 13.4 s (LibreOffice and poppler present, 0 skipped).
