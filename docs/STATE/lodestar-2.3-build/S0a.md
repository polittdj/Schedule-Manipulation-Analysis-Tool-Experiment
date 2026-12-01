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
  part of the file run: **48 mutants, 48 red by test name, 0 holes** at this point (51 of 51 on the final files, below). Each rule switched off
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

### 19:00–19:06 two refinements found by re-reading my own rules (each red first by a twin)
- **R6 reads the WHOLE next word**, not the piece a line holds: a word no line of the zone holds may start on a line of
  its own ("Report" / 100 characters / 100 / 95) — where such a word is broken is the layout's business. The first cut
  would have named the short line before it. Twin added (green), and its mutant ("next word as the lines cut it").
- **R2 also holds the DRAWN time scale to the stated chart**: `content_right` read one FIELD (`x1` / `summary_x1`) — "a
  claim derived from configuration describes intent" (QC-2). The year bands now end exactly at `x1`
  (`content_right [years]`). Measured first on the dumps: bands start at `x0` and end at `x1` to 0.0 pt, contiguous, on
  648/648 pristine and 648/648 under the 13-global patch. Three of my own twins moved the field without the scale and
  were named by the new check — corrected (they move both). Mutants: the tie switched off; the first band taken for
  the last.
- The lead committed these in-flight edits as `6e6a5459 LODESTAR 2.3 LEAD-checkpoint(S0a)` (UNVERIFIED at that
  moment); the proof below is on exactly those files (sha256 of the three instrument files recorded at the start and
  the end of the run in `out/final/head.txt`).

### 19:06–19:27 THE WHOLE PROOF, re-run on the FINAL instrument files (`probes/run_everything.sh`, logs `out/final/`)
One process at a time. `out/final/head.txt`: HEAD `6e6a5459`; sha256 of `page_space_oracle.py` (`ce01fd51…`),
`test_onepager_page_space.py` (`b3e2bc0d…`) and `page_space_population.py` (`0b435e1b…`) identical at the start and at
the end of the run, and `git status --short` empty: every number below is of the committed files.

| what | command (cwd = repo unless a scratch tree is named) | result |
|---|---|---|
| GREEN pristine 16:9 | `judge_dump.py NEW dumps/16x9.jsonl.gz 16x9` | **0 of 648** accused |
| RED only W, H (in memory), asked 11x17 | `judge_dump.py O22 dumps/naive…` / `NEW` | 2.2 oracle **0** / new **648 of 648** (T 324 `content_right` + `legend_not_at_foot`; C 324 `page_not_asked`) |
| the same, asked 16x9 | `judge_dump.py NEW dumps/naive… 16x9` | 324 Timelines named, 0 Compares (they ARE right 16:9 slides) |
| RED only the W, H source line | `judge_dump.py O22 / NEW dumps/whsrc… 11x17` | 2.2 oracle **0** / new **648 of 648** (`content_right` 648, `legend_not_at_foot` 648) |
| GREEN the 13-global patch | `judge_dump.py NEW dumps/full… 11x17` | **0 of 648** accused |
| each constant left at 16:9 | `omit_matrix.py NEW O22 dumps --missed` | the table above, unchanged: 11 live, each named on every slide it changes (missed 0), false 0; 2 dead |
| the new tests' teeth | `mutants.py <scratch tree>` | **51 mutants, 51 red by test name, 0 holes** (50 in the run; `R6 breaks off` re-run after its target line moved: red) |
| the file, today's tree | `time python -m pytest tests/reports/test_onepager_page_space.py -q -p no:cacheprovider --durations=5` | **225 passed, 68 skipped in 56.57 s** (wall 57.4 s) — BEFORE: 87 passed in 60.32 s |
| the files it can reach | `pytest tests/reports/test_onepager_layout_rules.py … test_onepager_painters.py` (6 files) | 190 passed in 79.2 s |
| | `pytest tests/reports/test_onepager_painters_render.py -rs` | 33 passed in 13.3 s, 0 skipped |
| | `pytest tests/lodestar/test_lodestar_glyph_table_browser.py` | 19 passed in 58.5 s |
| | `pytest tests/lodestar/test_lodestar_page_space_browser.py` | 31 passed in 229.5 s |
| | `pytest tests/web/test_onepager_page_space_browser.py` | 26 passed in 232.8 s |
| RED by test name, 16:9 population | scratch `whsrc_inst`: `pytest $T -k "population_has_this_fault or keeps_the or every_fault"` | **8 failed**: `…has_this_fault[timeline-page_not_asked]`, `[timeline-content_right]`, `[timeline-legend_not_at_foot]`, the same three `[compare-…]`, `…keeps_the_page[timeline]`, `[compare]` |
| RED by test name, 11 x 17 population | scratch `inst11` (pristine + instruments, the skip line deleted — `diff`: `171d170`): `pytest $T -k "11x17_page"` | **4 failed**: `…on_the_11x17_page[timeline-page_not_asked]`, `[compare-page_not_asked]`, `…keeps_the_11x17_page[timeline]`, `[compare]` — 324 + 324 = **648 of 648** `page_not_asked` |
| GREEN the same under the S1 stand-in | `PYTHONPATH=$PWD/src:probes pytest $T -p s1_shim` | **293 passed, 0 skipped in 95.00 s** (wall 96.5 s) = the file's runtime once S1b deletes the skip line |

`ruff check` and `ruff format --check` on the five files touched: clean. No `src/` file and no `.js` file touched.
The ONE skip line: `tests/reports/test_onepager_page_space.py:171`
(`pytest.skip("LODESTAR 2.3: deleted by S1b when the session carries the page size")`), the only `pytest.skip(` in the file.

KNOWN LIMITS of the six rules (stated, not hidden):
- R5 reads the STATED end of the swimlanes (`lanes_y1`), not the last band drawn. On 1,296 clean layouts they are the
  same number; whether bands must fill their zone on a deck slide is D2's "rows FILL each slide" default — the deck
  oracle's.
- R6 does not judge a deck slide's header (refused); it judges widths only, never the header zone's height.
- No rule names a legend wrapped short of its page's edge.
- R1 cannot run without an `Expect`: a caller that judges with no expectation is not told which page was wanted.

### 19:27–19:32 after the run: the doc guards, the 2.2 oracle on the hand-built twins, one comment corrected
- `python -m pytest tests/test_state_docs.py tests/guards/test_precommit_blocklist.py -q` (they read the docs tree
  this notes file is in) -> 103 passed in 24.8 s.
- The hand-built reds seen GREEN under the 2.2 oracle first (loaded from the pristine copy, same dicts): the "only w and
  h" twins (Compare and Timeline) -> `[]`; the 11 x 17 twin with `x1` left at 821 -> `[]`; `clean()` without `w` ->
  `[]`; `clean()` without `label_pt` -> `[]`. The new oracle: `content_right` + `legend_not_at_foot`;
  `chart_meets_summary`; `field_missing [w]`; `field_missing [label_pt]`.
- QC-2 on my own comments: every number quoted in a comment of the new tests re-computed. ONE was wrong — "Program
  review is 115 pt of a 930-pt zone" (it is 72.0 pt at 9 pt in the widest face; 120.0 at 15 pt) — corrected. A
  comment-only change; the file re-run on it: **225 passed, 68 skipped in 62.33 s** (the proof table's 56.57 s is the
  run before the comment; run-to-run the file takes 57–62 s, as it did before the stage: 60.32 s).

## HAND-OVER (what the stages after S0a must know)

### What exists now (`tests/reports/page_space_oracle.py`)
- `PAGES = {"16x9": (960.0, 540.0), "11x17": (1224.0, 792.0)}` — what an ask is compared with; the only page numbers
  in the module (pinned by AST).
- `Expect(lanes, items, title, *, page=(w, h))` — `page` is keyword-only and has NO default.
- `REQUIRED` (18 top-level fields), `REQUIRED_COMPARE` (`summary_x0`, `summary_x1` — owed by a layout carrying any of
  `summaries` / `summary_x0` / `summary_x1`), `REQUIRED_DATED` (`today_label_x`, `today_label_y` — owed when
  `today_x` is not None), and per object: `lanes[i].name_pt`, `summaries[i].pt`, `links[i].tag_pt` (a link that draws
  a tag). Not stated (absent, null, a string, a flag, NaN / inf; `w` / `h` also <= 0) -> `scene()` raises
  `FieldMissing(fields)`; `faults()` returns one `field_missing [<field>]` per field and judges nothing else.
- Seven new fault kinds: `field_missing` and `PAGE_KINDS` = `page_not_asked` (R1, needs `Expect`), `content_right`
  (R2: `summary_x1` | `x1` == w - 16, and the year bands end at `x1`), `chart_meets_summary` (R3: gap 5, width 118,
  every summary box spans the column), `legend_not_at_foot` (R4: rule at h - 36 with ink <= h - 17.5, or rule higher
  with the last line's ink == h - 17.5), `lanes_short_of_caption` (R5: `legend_y0 - lanes_y1 <= CAPTION_PT + 2.0`),
  `header_short_of_edge` (R6: an unforced line break, a word broken although a line holds it, a one-line title under
  15 pt that fits a point larger — in every painter's face and scale; a slide carrying `deck_marks` is REFUSED).
- R2–R6 are computed in `judge()` from fields kept in the `Scene` (`col_x0`, `chart_x1`, `summary_x`, `scale_x1`,
  `lanes_y1`, `legend_low`, `header`, `deck_marks`) — a painter's proof (`page_space_painters`) gets the same verdict.
- `PAINTER_SIZES` — the three sizes no layout field carries (year 7, CHANGE SUMMARY head 5.5, caption 6), pinned to
  `lodestar_studio.css` by `test_the_sizes_no_layout_field_carries_are_the_painters_own`; the same test pins
  `TITLE_SET` / `SUB_SET`'s export scales to `page_space_painters.EXPORT_SCALE` and to `onepager.js` /
  `onepager_compare.js`, and `TITLE_FULL_PT` to the layout's `TITLE_PT`.
- `tests/reports/page_space_population.py` (S0c's file — the smallest edit that lets an expectation name its page):
  `DEFAULT_PAGE`, `PAGE_SIZE_ATTR`, `expect(case, st, page="16x9")`, `build(case, page="16x9")`; a non-default page is
  set on the session (`setattr(st, PAGE_SIZE_ATTR[case.kind], page)`) before the page's own seam is called.

### S0b (owns the oracle next)
1. **A deck slide's header.** R6 names any slide with non-empty `deck_marks` (`header_short_of_edge [deck_marks]`,
   "refused, not judged"). The header is fitted ONCE per deck with room for the marks' widest form (D4): only the deck
   can state that edge. Supply it (an `Expect` field from the deck oracle, or a layout field in the Field contract) and
   judge against it; keep the refusal for a slide whose edge nobody supplied.
   `test_a_deck_slides_header_is_refused_until_its_deck_states_the_room_its_marks_take` pins today's refusal.
2. **`Scene.legend_low`** is the lowest ink of texts of role `legend`. A wrapped entry's lines and the stubs' key lines
   (`link_key`, placed in the legend zone) must be in it, or a grown legend whose last line is a key line is named by R4.
3. **Sizes for tier B.** `YEAR_PT`, `SUM_HEAD_PT`, `CAPTION_PT` are still this module's copies (pinned to the CSS).
   `text_under_floor` for every text needs them from the layout, or an arbiter moves them when the painters move.
   R5's bound is `CAPTION_PT + CAPTION_AIR`: it follows `CAPTION_PT`.
4. `Expect` construction now needs `page=`; R1 compares `(w, h)` only — the NAME (`page_size`) is not judged here.
5. A `LogSlide` is not a layout `scene()` reads (it would be `field_missing` many times over).
6. Still read with a fallback (39 `_num(obj, name, default)` reads, all per item / lane / legend entry / box / tick /
   band / link): positions. And `years[].label_x` absent = the 2.2 painters' rule.

### S0c
- Use `pop.build(case, page)` / `pop.expect(case, st, page)`; the first 648 cases and their layouts are untouched
  (`src` is pristine; the 16:9 dump's verdicts equal the 2.2 oracle's on its 26 kinds, 648/648).

### S1a
- Your instrument: `faults(layout, expect=Expect(..., page=PAGES["11x17"]))`. What each constant left at 16:9 looks
  like is the omission table above. Beyond the 13 globals, the oracle also names: a summary BOX not in the stated
  column (`_summary_box(x0=, x1=)` defaults are evaluated at definition time — a call that forgets them draws 16:9
  boxes: `chart_meets_summary [summary:i]`), and a time scale that does not end at `x1`.
- NOT named by any rule: a legend wrapped to a narrower measure than its page's (`legend_zone` / `place_legend` given
  a stale `x_right`). Your digest equality with the 13-global patch is the only net for it.
- The 13-global patch is `page_patch23.py` in the appendix (values written from A2's formulas).

### S1b
- Delete the ONE line `pytest.skip("LODESTAR 2.3: deleted by S1b when the session carries the page size")` in the
  fixture `found_11x17` of `tests/reports/test_onepager_page_space.py`. 68 tests then run; on a seam that ignores the
  setting they are red by `page_not_asked` on 648 of 648. Runtime of the file: about 60 s -> about 99 s.
- `pop.build` sets the attribute with a plain `setattr` on a fresh `SessionState` and calls
  `onepager_layout(st, today)` / `onepager_compare_layout(st, today)`.

### S2e, S2i, S3a
- S2e: see S0b item 1. S2i / S3a: changing `.lss-year-label`, `.lss-sum-head` or `.lss-dd text` in
  `lodestar_studio.css`, or `TITLE_F` / `SUB_F` in the two Polaris² scripts, turns the painter-size test red BY DESIGN:
  the oracle's copy must move with it (role O).
- LODESTAR's painter still has sizes of its own: `L.title_pt || 15`, `L.sub_pt || 6.2` (`lodestar_slide.js:183-184`).

## OPEN FOR THE LEAD
1. **Who states a deck slide's header edge** — the layout (a field S0b names) or the deck oracle (the widest mark of
   any slide)? Until then R6 refuses such a slide.
2. **The three painter-only sizes** (year label, CHANGE SUMMARY head, caption): layout fields (S0b's Field contract)
   or an arbiter's edit at the raise? The contract's S2i seam list names `lodestar_studio.css:337`, `:341`, `:382`,
   but S2i's row does not own that file and the oracle's copies are in an instrument file.
3. **A legend wrapped short of its page's edge** has no rule (above). Is it S0b's, with the legend's other rules?
4. **Nested positions** (39 reads) keep their 0.0 fallback: a hand-built layout must carry them. Require them too?
5. I edited `tests/reports/page_space_population.py` (S0c's file) by the smallest change that lets an expectation name
   its page, and one line each in `test_onepager_layout_rules.py` / `test_onepager_legend_caption.py` (`page=`).

## DIFFERS FROM THE CONTRACT (each measured, none tuned)
- `op.HEAD_X1` left at 16:9 changes **50 of 648** layouts (the attack: 7 of a 216-slide sample); all 50 named.
- R5 is ONE-SIDED and derived from the caption (`<= CAPTION_PT + 2.0`), not `lanes_y1 == legend_y0 - 7.5 +- 0.5`
  (the attack's probe): S2i's seam list moves `CAPTION_ZONE`. On 1,296 clean layouts the strip is exactly 7.5.
- R3 also holds every summary box to the column; R4 also names legend ink past the floor; R2 also holds the year bands
  to `x1`; R6 allows a point of slack (the attack: half a point), adds the broken-word clause and refuses deck slides.
- A seventh kind, `field_missing`, and more required fields than `w` / `h`.
- `Expect.page` is `(w, h)` and required by keyword (the contract says only "Expect.page").
- The contract's "0 of 1,296 falsely accused" and "648 of 648 named", "11 live constants": reproduced exactly.

## UNVERIFIED
- That S1b's real seam reads the setting the way `pop.build` sets it: seen GREEN only under a scratch stand-in
  (`s1_shim.py`: the 13-global patch for the length of the call).
- LODESTAR's own session class (`LodestarState`) is not what the population builds on (`web.state.SessionState`).
- R6 judges a header line in LODESTAR's faces and Helvetica(-Bold) at the export scales — the faces the layout itself
  fits; the Polaris² pages' own face has no advance table here.

## APPENDIX — the probes (the scratch directory is not durable; these are their sources)

Run from a scratch tree (`mk_tree.sh`) or the repository root with `PYTHONPATH=<tree>/src`; none of them writes
to the tree it reads. `S` in the shell scripts is the session's scratch directory.

### `page_patch23.py`

```python
"""In-memory page patches for S0a's red-first measurements (scratch copies only).

The 13 page-dependent module globals are the ones `census_globals.py` finds in the pristine tree
(11 read by a function, 2 dead). Each 11 x 17 value is written from the CONTRACT's page
(A2: right = w - 16, legend_y0 = h - 36, legend_floor = h - 17.5) and the modules' own
page-INDEPENDENT constants - never from the oracle under test.

modes
  16x9            nothing patched
  naive           ONLY onepager.W / onepager.H reassigned after import (what the attack measured)
  full            all 13
  omit:op.X1      all 13, then that ONE put back to its pristine (16:9) value
"""
import importlib

PW, PH = 1224.0, 792.0
GLOBALS = (
    "op.W", "op.H", "op.X1", "op.HEAD_X1", "op.LEGEND_Y0", "op.LANES_Y1", "op.LEGEND_FLOOR",
    "oc.W", "oc.H", "oc.LANES_Y1", "oc.X1", "oc.SUMMARY_X0", "oc.SUMMARY_X1",
)
LIVE = tuple(g for g in GLOBALS if not g.endswith("LANES_Y1"))


def modules():
    op = importlib.import_module("schedule_forensics.reports.onepager")
    oc = importlib.import_module("schedule_forensics.reports.onepager_compare")
    return {"op": op, "oc": oc}


def values(mods):
    """The 11 x 17 value of each of the 13 globals."""
    op, oc = mods["op"], mods["oc"]
    right = PW - 16.0
    legend_y0 = PH - op.BOTTOM - op.LEGEND_H
    assert legend_y0 == PH - 36.0, legend_y0
    chart_x1 = right - oc.SUMMARY_W - oc.SUMMARY_GAP
    return {
        "op.W": PW, "op.H": PH, "op.X1": right, "op.HEAD_X1": right, "op.LEGEND_Y0": legend_y0,
        "op.LANES_Y1": legend_y0 - op.CAPTION_ZONE, "op.LEGEND_FLOOR": PH - 17.5,
        "oc.W": PW, "oc.H": PH, "oc.LANES_Y1": legend_y0 - op.CAPTION_ZONE, "oc.X1": chart_x1,
        "oc.SUMMARY_X0": chart_x1 + oc.SUMMARY_GAP, "oc.SUMMARY_X1": right,
    }


def apply(mode):
    mods = modules()
    pristine = {g: getattr(mods[g[:2]], g[3:]) for g in GLOBALS}
    if mode == "16x9":
        return pristine, {}
    new = values(mods)
    if mode == "naive":
        chosen = {"op.W": PW, "op.H": PH}
    elif mode == "full":
        chosen = dict(new)
    elif mode.startswith("omit:"):
        left = mode[5:]
        assert left in GLOBALS, left
        chosen = {g: v for g, v in new.items() if g != left}
    elif mode.startswith("only:"):
        names = mode[5:].split(",")
        assert all(n in GLOBALS for n in names), names
        chosen = {g: new[g] for g in names}
    else:
        raise SystemExit(f"unknown mode {mode!r}")
    for g, v in chosen.items():
        setattr(mods[g[:2]], g[3:], v)
    return pristine, chosen
```

### `dump_pop.py`

```python
"""Build the whole page-space population on a scratch tree under a page patch and DUMP every
layout as the JSON the browser receives (dataclasses.asdict), with what the case expects.

Usage: PYTHONPATH=<tree>/src python dump_pop.py <tree> <mode> <out.jsonl.gz> [stride]
Each line: {"ident", "kind", "layout", "lanes", "items", "title", "old_faults": {kind: n}}
`old_faults` is the verdict of the TREE'S OWN oracle on the live layout object (the 2.2 oracle on
a pristine tree) - so a judge that re-reads the dump can be checked against it.
"""
import dataclasses
import gzip
import json
import os
import sys
import time

tree, mode, out = sys.argv[1], sys.argv[2], sys.argv[3]
stride = int(sys.argv[4]) if len(sys.argv) > 4 else 1
sys.path.insert(0, os.path.join(tree, "tests"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import schedule_forensics  # noqa: E402

assert os.path.realpath(schedule_forensics.__file__).startswith(os.path.realpath(tree)), (
    schedule_forensics.__file__, tree)
import page_patch23  # noqa: E402

pristine, chosen = page_patch23.apply(mode)
from reports import page_space_population as pop  # noqa: E402
from reports.page_space_oracle import by_kind, faults  # noqa: E402

t0 = time.time()
n = 0
with gzip.open(out, "wt", encoding="utf-8") as fh:
    for case in [*pop.timeline_cases(), *pop.compare_cases()][::stride]:
        lay, expect = pop.build(case)
        rec = {
            "ident": case.ident,
            "kind": case.kind,
            "layout": dataclasses.asdict(lay),
            "lanes": list(expect.lanes),
            "items": [list(i) for i in expect.items],
            "title": expect.title,
            "old_faults": by_kind(faults(lay, expect=expect)),
        }
        fh.write(json.dumps(rec) + "\n")
        n += 1
print(json.dumps({"tree": tree, "mode": mode, "patched": chosen, "cases": n, "secs": round(time.time() - t0, 1), "out": out}))
```

### `judge_dump.py`

```python
"""Judge a dumped population (dump_pop.py) with an oracle loaded FROM A FILE - the 2.2 oracle
(pristine copy) or the one under construction - without rebuilding a layout.

Usage: python judge_dump.py <oracle.py> <dump.jsonl.gz> <asked: 16x9|11x17> [--show N] [--idents]
Prints one JSON line: slides, slides accused, faults by kind, slides by kind; and how many
slides' verdict on the 26 kinds the 2.2 oracle knows differs from `old_faults` (the verdict of
the tree's own oracle on the LIVE object, stored by the dump) - 0 says re-reading the JSON
changes nothing.
"""
import collections
import gzip
import importlib.util
import json
import os
import sys

PAGES = {"16x9": (960.0, 540.0), "11x17": (1224.0, 792.0)}
KINDS_2_2 = {
    "off_slide", "shape_off_slide", "shape_outside_band", "text_on_text", "label_on_glyph",
    "lane_line_outside_gutter", "lane_block_outside_band", "lane_name_cut", "lane_name_broken_word",
    "band_below_legend", "bands_overlap", "legend_above_rule", "legend_lane_cut", "label_cut",
    "ellipsis", "summary_outside_box", "today_line_on_label", "today_line_on_text", "item_missing",
    "lane_not_operators", "title_cut", "label_not_by_own_shape", "label_row_shared",
    "label_far_under_shape", "marker_on_text", "caption_on_legend",
}
path, dump, asked = sys.argv[1], sys.argv[2], sys.argv[3]
show = int(sys.argv[sys.argv.index("--show") + 1]) if "--show" in sys.argv else 0
spec = importlib.util.spec_from_file_location("oracle_under_test", path)
oracle = importlib.util.module_from_spec(spec)
sys.modules["oracle_under_test"] = oracle
spec.loader.exec_module(oracle)
has_page = "page" in oracle.Expect.__dataclass_fields__

n = accused = disagree = 0
kinds = collections.Counter()
slides = collections.Counter()
by = {"timeline": collections.Counter(), "compare": collections.Counter()}
accused_by = collections.Counter()
total_by = collections.Counter()
shown = collections.Counter()
idents = {}
for line in gzip.open(dump, "rt", encoding="utf-8"):
    rec = json.loads(line)
    n += 1
    total_by[rec["kind"]] += 1
    kw = {"page": PAGES[asked]} if has_page else {}
    expect = oracle.Expect(
        tuple(rec["lanes"]), tuple(tuple(i) for i in rec["items"]), rec["title"], **kw
    )
    found = oracle.faults(rec["layout"], expect=expect)
    got = collections.Counter(f.kind for f in found)
    if found:
        accused += 1
        accused_by[rec["kind"]] += 1
    for k, c in got.items():
        kinds[k] += c
        slides[k] += 1
        by[rec["kind"]][k] += 1
        idents.setdefault(k, []).append(rec["ident"])
    for f in found:
        if shown[f.kind] < show:
            shown[f.kind] += 1
            print(f"  {rec['ident']}: {f}")
    if {k: c for k, c in got.items() if k in KINDS_2_2} != dict(rec["old_faults"]):
        disagree += 1
print(json.dumps({
    "oracle": os.path.abspath(path).replace(os.path.expanduser("~"), "~")[-70:],
    "dump": os.path.basename(dump),
    "asked": asked,
    "slides": n,
    "slides_accused": accused,
    "accused": {k: f"{accused_by[k]}/{total_by[k]}" for k in ("timeline", "compare")},
    "faults_by_kind": dict(kinds.most_common()),
    "slides_by_kind": dict(slides.most_common()),
    "slides_by_kind_timeline": dict(by["timeline"].most_common()),
    "slides_by_kind_compare": dict(by["compare"].most_common()),
    "differs_from_live_2_2_verdict_on_its_26_kinds": disagree,
}))
if "--idents" in sys.argv:
    for k, v in idents.items():
        print(k, len(v), v[:12])
```

### `omit_matrix.py`

```python
"""The omission matrix: the 13-global patch with ONE global left at its 16:9 value, per global.

For each `omit_<mod>_<NAME>.jsonl.gz` dump against `full.jsonl.gz`:
  changed   - layouts whose JSON differs from the full patch's (the omission is LIVE on that slide)
  accused   - slides the oracle under test faults (asked: 11x17), by kind
  missed    - changed and NOT accused        (a hole)
  false     - accused and NOT changed        (must be 0: an unchanged layout is the correct one)
  old       - slides the 2.2 oracle accuses  (how blind it was)
Usage: python omit_matrix.py <new oracle.py> <old oracle.py> <dumps dir> [--missed]
"""
import collections
import glob
import gzip
import hashlib
import importlib.util
import json
import os
import sys

PAGE = (1224.0, 792.0)
new_path, old_path, dumps = sys.argv[1], sys.argv[2], sys.argv[3]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


new, old = load(new_path, "oracle_new"), load(old_path, "oracle_old")


def records(path):
    for line in gzip.open(path, "rt", encoding="utf-8"):
        yield json.loads(line)


def digest(layout):
    return hashlib.sha256(json.dumps(layout, sort_keys=True).encode()).hexdigest()


full = {r["ident"]: digest(r["layout"]) for r in records(os.path.join(dumps, "full.jsonl.gz"))}
print(f"full patch: {len(full)} layouts")
rows = []
for path in sorted(glob.glob(os.path.join(dumps, "omit_*.jsonl.gz"))):
    name = os.path.basename(path)[5:-9].replace("_", ".", 1)
    stat = collections.Counter()
    kinds = collections.Counter()
    missed, false = [], []
    for r in records(path):
        lanes, items = tuple(r["lanes"]), tuple(tuple(i) for i in r["items"])
        got = new.faults(r["layout"], expect=new.Expect(lanes, items, r["title"], page=PAGE))
        was = old.faults(r["layout"], expect=old.Expect(lanes, items, r["title"]))
        changed = digest(r["layout"]) != full[r["ident"]]
        k = r["kind"][0].upper()
        stat["n"] += 1
        stat[f"changed_{k}"] += changed
        stat[f"accused_{k}"] += bool(got)
        stat["old"] += bool(was)
        page = {f.kind for f in got} & set(new.PAGE_KINDS) | ({"field_missing"} & {f.kind for f in got})
        stat["by_page_rule"] += bool(page)
        for kind in {f.kind for f in got}:
            kinds[kind] += 1
        if changed and not got:
            missed.append(r["ident"])
        if got and not changed:
            false.append(r["ident"])
    rows.append((name, stat, kinds, missed, false))
    print(json.dumps({
        "left_at_16x9": name, "slides": stat["n"],
        "changed": f"T {stat['changed_T']} + C {stat['changed_C']}",
        "accused": f"T {stat['accused_T']} + C {stat['accused_C']}",
        "accused_by_a_page_rule": stat["by_page_rule"],
        "missed(changed, not accused)": len(missed), "false(accused, unchanged)": len(false),
        "accused_by_2.2_oracle": stat["old"], "slides_by_kind": dict(kinds.most_common()),
    }))
    if "--missed" in sys.argv and missed:
        print("   missed:", missed[:10])
    if false:
        print("   FALSE:", false[:10])
```

### `s1_shim.py`

```python
"""A SCRATCH-ONLY stand-in for stages S1a + S1b, loaded as a pytest plugin (-p s1_shim).

It makes the two page seams honour the session's page-size setting the crudest way possible -
the 13-global patch for the length of the call - so that S0a's 11 x 17 population test can be
seen GREEN before the real page parameter exists. Nothing here is the product.
"""
import page_patch23

from schedule_forensics.web import onepager as page_timeline
from schedule_forensics.web import onepager_compare as page_compare


def _wrap(mod, name, attr):
    real = getattr(mod, name)

    def seam(st, today, *args, **kwargs):
        if getattr(st, attr, "16x9") != "11x17":
            return real(st, today, *args, **kwargs)
        mods = page_patch23.modules()
        old = {g: getattr(mods[g[:2]], g[3:]) for g in page_patch23.GLOBALS}
        for g, v in page_patch23.values(mods).items():
            setattr(mods[g[:2]], g[3:], v)
        try:
            return real(st, today, *args, **kwargs)
        finally:
            for g, v in old.items():
                setattr(mods[g[:2]], g[3:], v)

    setattr(mod, name, seam)


_wrap(page_timeline, "onepager_layout", "onepager_page_size")
_wrap(page_compare, "onepager_compare_layout", "onepager_compare_page_size")
```

### `mk_tree.sh`

```bash
#!/bin/bash
# mk_tree.sh <name> [base]: a scratch tree = <base>'s src + tests + pyproject (default: pristine 88fd0cf8),
# with the working tree's five instrument / call-site files laid over it.
set -e
name=$1; base=${2:-/tmp/claude-0/-home-user-Schedule-Manipulation-Analysis-Tool-Experiment/f4c2be1c-7a82-5681-b6db-ec9da3490bb2/scratchpad/pristine23}
T=/tmp/claude-0/-home-user-Schedule-Manipulation-Analysis-Tool-Experiment/f4c2be1c-7a82-5681-b6db-ec9da3490bb2/scratchpad/build23/S0a/$name
rm -rf $T; mkdir -p $T
cp -r $base/src $base/tests $base/pyproject.toml $T/
for f in page_space_oracle.py test_onepager_page_space.py page_space_population.py test_onepager_layout_rules.py test_onepager_legend_caption.py; do
  cp /home/user/Schedule-Manipulation-Analysis-Tool-Experiment/tests/reports/$f $T/tests/reports/$f
done
echo $T
```

### `mutants.py`

```python
"""Teeth of S0a's new tests: ONE mutation at a time on a scratch tree (pristine src + the
instrument files), the hand-built part of tests/reports/test_onepager_page_space.py run, and the
tests that go red listed BY NAME. A mutant that turns nothing red is a hole.

Usage: python mutants.py <scratch tree> [name ...]
"""
import re
import subprocess
import sys
from pathlib import Path

tree = Path(sys.argv[1])
only = set(sys.argv[2:])
ORACLE = "tests/reports/page_space_oracle.py"
POP = "tests/reports/page_space_population.py"
TEST = "tests/reports/test_onepager_page_space.py"

MUTANTS = [
    # name, file, old, new
    ("R1 off", ORACLE,
     "    if abs(sc.w - want_w) > EPS or abs(sc.h - want_h) > EPS:\n",
     "    if False:\n"),
    ("R1 width only", ORACLE,
     "    if abs(sc.w - want_w) > EPS or abs(sc.h - want_h) > EPS:\n",
     "    if abs(sc.w - want_w) > EPS:\n"),
    ("R2 off", ORACLE, "    if abs(edge - right) > EPS:\n", "    if False:\n"),
    ("R2 reads x1 on a Compare", ORACLE,
     '    edge, name = (sc.chart_x1, "x1") if sc.summary_x is None else (sc.summary_x[1], "summary_x1")\n',
     '    edge, name = (sc.chart_x1, "x1") if sc.summary_x is None else (sc.chart_x1 + SUMMARY_GAP + SUMMARY_W, "summary_x1")\n'),
    ("R2 the drawn scale not held to the stated chart", ORACLE,
     "    if sc.scale_x1 is not None and abs(sc.scale_x1 - sc.chart_x1) > EPS:\n", "    if False:\n"),
    ("R2 the scale's FIRST band taken for its end", ORACLE,
     "        sc.scale_x1 = x1 if sc.scale_x1 is None else max(sc.scale_x1, x1)\n",
     "        sc.scale_x1 = x1 if sc.scale_x1 is None else sc.scale_x1\n"),
    ("R2 short only", ORACLE, "    if abs(edge - right) > EPS:\n", "    if right - edge > EPS:\n"),
    ("R3 column off", ORACLE,
     "        if abs(gap - SUMMARY_GAP) > EPS or abs(width - SUMMARY_W) > EPS:\n", "        if False:\n"),
    ("R3 gap only", ORACLE,
     "        if abs(gap - SUMMARY_GAP) > EPS or abs(width - SUMMARY_W) > EPS:\n",
     "        if gap - SUMMARY_GAP > EPS:\n"),
    ("R3 boxes off", ORACLE,
     "            if abs(bx0 - x0) > EPS or abs(bx1 - x1) > EPS:\n", "            if False:\n"),
    ("R4 below off", ORACLE, "    if sc.legend_y0 > foot + EPS:\n", "    if False:\n"),
    ("R4 floor off", ORACLE, "    elif low is not None and low > floor + EPS:\n", "    elif False:\n"),
    ("R4 grown off", ORACLE,
     "    elif sc.legend_y0 < foot - EPS and (low is None or low < floor - EPS):\n", "    elif False:\n"),
    ("R4 grown: any rule above passes", ORACLE,
     "    elif sc.legend_y0 < foot - EPS and (low is None or low < floor - EPS):\n",
     "    elif sc.legend_y0 < foot - EPS and low is None:\n"),
    ("R4 foot 16:9 literal", ORACLE,
     "    foot, floor, low = sc.h - LEGEND_FOOT, sc.h - LEGEND_FLOOR, sc.legend_low\n",
     "    foot, floor, low = 504.0, 522.5, sc.legend_low\n"),
    ("R5 off", ORACLE, "    if strip > most + EPS:\n", "    if False:\n"),
    ("R5 air 30", ORACLE, "CAPTION_AIR = 2.0\n", "CAPTION_AIR = 30.0\n"),
    ("R6 breaks off", ORACLE,
     '            elif _fits(f"{line} {word}", pt, faces, width):\n', "            elif False:\n"),
    ("R6 words off", ORACLE, "                if _fits(word, pt, faces, width):\n", "                if False:\n"),
    ("R6 next word as the lines cut it", ORACLE,
     "                word = text[start : len(text) if end < 0 else end]\n", "                pass\n"),
    ("R6 size off", ORACLE,
     '        if role == "title" and len(lines) == 1 and pt < TITLE_FULL_PT - EPS:\n', "        if False:\n"),
    ("R6 subtitle not judged", ORACLE,
     "    for role, pt, lines, whole in sc.header:\n", "    for role, pt, lines, whole in sc.header[:1]:\n"),
    ("R6 zone is the 16:9 zone", ORACLE,
     "    width = sc.w - PAGE_RIGHT - sc.col_x0\n", "    width = 930.0\n"),
    ("R6 one face", ORACLE,
     "    (om.HELVETICA_BOLD, 16.0 / 15.0),\n", ""),
    ("page rules never run", ORACLE, "    _page_faults(sc, out)\n", ""),
    ("w defaults to 960", ORACLE,
     '        self.sc = Scene(w=self.need("w", positive=True), h=self.need("h", positive=True))\n',
     '        self.sc = Scene(w=_num(layout, "w", 960.0), h=self.need("h", positive=True))\n'),
    ("h defaults to 540", ORACLE,
     '        self.sc = Scene(w=self.need("w", positive=True), h=self.need("h", positive=True))\n',
     '        self.sc = Scene(w=self.need("w", positive=True), h=_num(layout, "h", 540.0))\n'),
    ("a zero page is a page", ORACLE,
     '        self.sc = Scene(w=self.need("w", positive=True), h=self.need("h", positive=True))\n',
     '        self.sc = Scene(w=self.need("w"), h=self.need("h"))\n'),
    ("name column defaults to 14 / 108", ORACLE,
     '    col_x0, col_x1 = b.need("lane_col_x0"), b.need("lane_col_x1")\n',
     '    col_x0, col_x1 = _num(lay, "lane_col_x0", 14.0), _num(lay, "lane_col_x1", 108.0)\n'),
    ("title_pt defaults to 15", ORACLE,
     '    title_pt, sub_pt = b.need("title_pt"), b.need("sub_pt")\n',
     '    title_pt, sub_pt = _num(lay, "title_pt", 15.0), b.need("sub_pt")\n'),
    ("label_pt defaults to 0", ORACLE,
     '    label_pt = b.need("label_pt")\n', '    label_pt = _num(lay, "label_pt", 0.0)\n'),
    ("legend_y0 defaults to h", ORACLE,
     '    sc.legend_y0 = b.need("legend_y0")\n', '    sc.legend_y0 = _num(lay, "legend_y0", sc.h)\n'),
    ("tag_pt defaults to 5", ORACLE,
     '                b.need("tag_pt", of=ln, where=f"links[{i}].tag_pt"),\n',
     '                _num(ln, "tag_pt", 5.0),\n'),
    ("name_pt defaults to 0", ORACLE,
     '        pt = b.need("name_pt", of=ln, where=f"lanes[{i}].name_pt")\n',
     '        pt = _num(ln, "name_pt", 0.0)\n'),
    ("summary pt defaults to 0", ORACLE,
     '        pt = b.need("pt", of=s, where=f"summaries[{i}].pt")\n',
     '        pt = _num(s, "pt", 0.0)\n'),
    ("the caption's place defaults to 0", ORACLE,
     '            b.need("today_label_x"),\n            b.need("today_label_y"),\n',
     '            _num(lay, "today_label_x", 0.0),\n            _num(lay, "today_label_y", 0.0),\n'),
    ("a deck slide is judged against the whole width", ORACLE,
     "    if sc.deck_marks:\n", "    if False:\n"),
    ("the title's full size is 14", ORACLE,
     "TITLE_FULL_PT, HEADER_SLACK_PT = 15.0, 1.0\n", "TITLE_FULL_PT, HEADER_SLACK_PT = 14.0, 1.0\n"),
    ("missing fields are not raised", ORACLE,
     "    if b.missing:\n        raise FieldMissing(b.missing)\n", ""),
    ("a string is a number", ORACLE,
     "    if isinstance(value, bool) or not isinstance(value, (int, float)):\n        return None\n"
     "    return float(value) if math.isfinite(value) else None\n",
     "    try:\n        return float(value)\n    except (TypeError, ValueError):\n        return None\n"),
    ("Expect.page has a default", ORACLE,
     "    page: tuple[float, float] = field(kw_only=True)\n",
     "    page: tuple[float, float] = field(default=(960.0, 540.0), kw_only=True)\n"),
    ("Expect.page positional", ORACLE,
     "    page: tuple[float, float] = field(kw_only=True)\n",
     "    page: tuple[float, float] = (960.0, 540.0)\n"),
    ("a Compare is only `summaries`", ORACLE,
     '    compare = any(_get(lay, k) is not None for k in ("summaries", *REQUIRED_COMPARE))\n',
     '    compare = summaries is not None\n'),
    ("caption modelled at 7 pt", ORACLE, "CAPTION_PT = 6.0\n", "CAPTION_PT = 7.0\n"),
    ("summary head modelled at 7 pt", ORACLE,
     'SUM_HEAD, SUM_HEAD_PT, SUM_HEAD_TRACK, SUM_HEAD_DX = "CHANGE SUMMARY", 5.5, 0.6, 2.0\n',
     'SUM_HEAD, SUM_HEAD_PT, SUM_HEAD_TRACK, SUM_HEAD_DX = "CHANGE SUMMARY", 7.0, 0.6, 2.0\n'),
    ("subtitle export scale 1.0", ORACLE,
     "SUB_SET: tuple[tuple[str, float], ...] = ((om.MONO, 1.0), (om.HELVETICA, 7.5 / 6.2))\n",
     "SUB_SET: tuple[tuple[str, float], ...] = ((om.MONO, 1.0), (om.HELVETICA, 1.0))\n"),
    ("a page literal in a rule", ORACLE,
     "    right = sc.w - PAGE_RIGHT\n    edge, name", "    right = sc.w - PAGE_RIGHT if sc.w != 960.0 else 944.0\n    edge, name"),
    ("11x17 is 1224 x 791", ORACLE, '"11x17": (1224.0, 792.0)}', '"11x17": (1224.0, 791.0)}'),
    ("build ignores the page asked", POP,
     "    if page != DEFAULT_PAGE:\n        setattr(st, PAGE_SIZE_ATTR[case.kind], page)\n", ""),
    ("build sets the other page's attribute", POP,
     "        setattr(st, PAGE_SIZE_ATTR[case.kind], page)\n",
     '        setattr(st, PAGE_SIZE_ATTR["compare" if case.kind == "timeline" else "timeline"], page)\n'),
    ("expect ignores the page asked", POP,
     "    return lay, expect(case, st, page)\n", "    return lay, expect(case, st)\n"),
]

names = [m[0] for m in MUTANTS]
assert len(names) == len(set(names))
holes = 0
for name, rel, old, new in MUTANTS:
    if only and name not in only:
        continue
    path = tree / rel
    source = path.read_text(encoding="utf-8")
    if source.count(old) != 1:
        print(f"!! {name}: the text to mutate occurs {source.count(old)} times in {rel}")
        holes += 1
        continue
    path.write_text(source.replace(old, new), encoding="utf-8")
    try:
        done = subprocess.run(
            [sys.executable, "-m", "pytest", TEST, "-q", "-p", "no:cacheprovider", "-rf",
             "-k", "not population_has_this_fault and not keeps_the and not every_fault"],
            cwd=tree, capture_output=True, text=True, timeout=600,
        )
    finally:
        path.write_text(source, encoding="utf-8")
    failed = re.findall(r"^(?:FAILED|ERROR) \S+?::(.+?)(?: - .*)?$", done.stdout, flags=re.M)
    funcs = sorted({f.split("[")[0] for f in failed})
    tail = done.stdout.strip().splitlines()[-1] if done.stdout.strip() else done.stderr.strip()[-200:]
    if not failed:
        holes += 1
    print(f"{'HOLE' if not failed else 'red '} | {name} | {len(failed)} test(s) | {'; '.join(funcs)} | {tail}")
print(f"\n{holes} mutant(s) turned nothing red")
```

### `run_everything.sh`

```bash
#!/bin/bash
# The whole proof of stage S0a on the FINAL instrument files, one process at a time. Logs: out/final/
S=/tmp/claude-0/-home-user-Schedule-Manipulation-Analysis-Tool-Experiment/f4c2be1c-7a82-5681-b6db-ec9da3490bb2/scratchpad; P=/tmp/claude-0/-home-user-Schedule-Manipulation-Analysis-Tool-Experiment/f4c2be1c-7a82-5681-b6db-ec9da3490bb2/scratchpad/build23/S0a/probes; R=/home/user/Schedule-Manipulation-Analysis-Tool-Experiment; D=/tmp/claude-0/-home-user-Schedule-Manipulation-Analysis-Tool-Experiment/f4c2be1c-7a82-5681-b6db-ec9da3490bb2/scratchpad/build23/S0a/dumps; O=/tmp/claude-0/-home-user-Schedule-Manipulation-Analysis-Tool-Experiment/f4c2be1c-7a82-5681-b6db-ec9da3490bb2/scratchpad/build23/S0a/out/final
T=tests/reports/test_onepager_page_space.py
SKIP='    pytest.skip("LODESTAR 2.3: deleted by S1b when the session carries the page size")'
rm -f $O/*.done
git -C $R rev-parse HEAD > $O/head.txt; (cd $R && sha256sum tests/reports/page_space_oracle.py $T tests/reports/page_space_population.py) >> $O/head.txt
# 1. the dumps, re-judged; the omission matrix
cd $R
NEW=tests/reports/page_space_oracle.py; O22=$S/pristine23/tests/reports/page_space_oracle.py
( python $P/judge_dump.py $NEW $D/16x9.jsonl.gz 16x9; python $P/judge_dump.py $O22 $D/naive.jsonl.gz 11x17; python $P/judge_dump.py $NEW $D/naive.jsonl.gz 11x17; python $P/judge_dump.py $NEW $D/naive.jsonl.gz 16x9; python $P/judge_dump.py $O22 $D/whsrc.jsonl.gz 11x17; python $P/judge_dump.py $NEW $D/whsrc.jsonl.gz 11x17; python $P/judge_dump.py $O22 $D/full.jsonl.gz 11x17; python $P/judge_dump.py $NEW $D/full.jsonl.gz 11x17 ) > $O/judge.txt 2>&1
python $P/omit_matrix.py $NEW $O22 $D --missed > $O/omit_matrix.txt 2>&1
echo 1 > $O/step1.done
# 2. the mutants
$P/mk_tree.sh inst > /dev/null
cd $S/build23/S0a/inst && PYTHONPATH=$PWD/src PYTHONDONTWRITEBYTECODE=1 python $P/mutants.py $PWD > $O/mutants.txt 2>&1
echo 2 > $O/step2.done
# 3. the file itself, timed; the caller files
cd $R
{ time python -m pytest $T -q -p no:cacheprovider --durations=5 ; } > $O/after.log 2>&1; echo "exit=$?" >> $O/after.log
{ time python -m pytest tests/reports/test_onepager_layout_rules.py tests/reports/test_onepager_legend_caption.py tests/reports/test_onepager_label_ghost.py tests/reports/test_onepager_label_drop.py tests/reports/test_onepager_log_counts.py tests/reports/test_onepager_painters.py -q -p no:cacheprovider ; } > $O/callers.log 2>&1; echo "exit=$?" >> $O/callers.log
{ time python -m pytest tests/reports/test_onepager_painters_render.py -q -p no:cacheprovider -rs ; } > $O/render.log 2>&1; echo "exit=$?" >> $O/render.log
echo 3 > $O/step3.done
# 4. the population tests RED by name on mutated trees, then GREEN under the S1 stand-in
$P/mk_tree.sh whsrc_inst $S/build23/S0a/tree_whsrc > /dev/null
cd $S/build23/S0a/whsrc_inst && PYTHONPATH=$PWD/src PYTHONDONTWRITEBYTECODE=1 python -m pytest $T -q -p no:cacheprovider -rf -k "population_has_this_fault or keeps_the or every_fault" > $O/red_whsrc_16x9.log 2>&1
echo "exit=$?" >> $O/red_whsrc_16x9.log
$P/mk_tree.sh inst11 > /dev/null
cd $S/build23/S0a/inst11
grep -vF "$SKIP" $T > $T.tmp && mv $T.tmp $T
diff $R/$T $T > $O/skip_line.diff
PYTHONPATH=$PWD/src PYTHONDONTWRITEBYTECODE=1 python -m pytest $T -q -p no:cacheprovider -rf -k "11x17_page" > $O/red_pristine_11x17.log 2>&1
echo "exit=$?" >> $O/red_pristine_11x17.log
{ time env PYTHONPATH=$PWD/src:$P PYTHONDONTWRITEBYTECODE=1 python -m pytest $T -q -p no:cacheprovider -p s1_shim --durations=4 ; } > $O/green_shim_11x17.log 2>&1
echo "exit=$?" >> $O/green_shim_11x17.log
echo 4 > $O/step4.done
# 5. the browser files that use the instruments, one browser at a time
cd $R
for f in tests/lodestar/test_lodestar_glyph_table_browser.py tests/lodestar/test_lodestar_page_space_browser.py tests/web/test_onepager_page_space_browser.py; do
  n=$(basename $f .py); { time python -m pytest $f -q -p no:cacheprovider -rs -rf ; } > $O/browser_$n.log 2>&1; echo "exit=$?" >> $O/browser_$n.log
done
(cd $R && sha256sum tests/reports/page_space_oracle.py $T tests/reports/page_space_population.py) >> $O/head.txt
echo 5 > $O/all.done
```

### `census_globals.py`

```python
"""Which module globals of the two layout modules depend on the page, and which function reads each.

AST only (no import). For reports/onepager.py and reports/onepager_compare.py:
  * module-level assignments whose VALUE mentions W / H (transitively) or one of the page literals
    (944.0, 522.5) -> the page-dependent globals;
  * by-name imports of those globals into onepager_compare.py (a frozen copy);
  * for each, every FUNCTION whose body loads the name (live) - none = dead in src.
Usage: python census_globals.py <tree>
"""
import ast
import sys
from pathlib import Path

tree_root = Path(sys.argv[1])
SRC = tree_root / "src" / "schedule_forensics"
files = {"op": SRC / "reports" / "onepager.py", "oc": SRC / "reports" / "onepager_compare.py"}
PAGE_LITERALS = {960.0, 540.0, 944.0, 522.5, 504.0, 496.5, 821.0, 826.0}


def names_in(node):
    return {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}


def consts_in(node):
    return {float(n.value) for n in ast.walk(node) if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool)}


page = {}  # (mod, name) -> why
trees = {m: ast.parse(p.read_text(encoding="utf-8")) for m, p in files.items()}
# pass 1: onepager.py's own page globals, to a fixed point
changed = True
seed = {("op", "W"), ("op", "H")}
while changed:
    changed = False
    for m in ("op", "oc"):
        for node in trees[m].body:
            if isinstance(node, ast.ImportFrom) and m == "oc" and (node.module or "").endswith("onepager"):
                for a in node.names:
                    if ("op", a.name) in page or ("op", a.name) in seed:
                        key = ("oc", a.asname or a.name)
                        if key not in page:
                            page[key] = f"by-name import of op.{a.name} (line {node.lineno})"
                            changed = True
            if not isinstance(node, (ast.Assign, ast.AnnAssign)):
                continue
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            value = node.value
            if value is None:
                continue
            tnames = []
            for t in targets:
                tnames += [n.id for n in ast.walk(t) if isinstance(n, ast.Name)]
            used = names_in(value)
            lits = consts_in(value) & PAGE_LITERALS
            # tuple assignment: map element-wise when possible
            pairs = []
            if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Tuple) and isinstance(value, ast.Tuple):
                for t, v in zip(node.targets[0].elts, value.elts):
                    pairs.append((t.id, names_in(v), consts_in(v) & PAGE_LITERALS))
            else:
                pairs = [(n, used, lits) for n in tnames]
            for name, u, l in pairs:
                why = None
                if (m, name) in seed:
                    why = "the page itself"
                dep = [x for x in u if (m, x) in page or (m, x) in seed]
                if dep:
                    why = f"derived from {sorted(dep)}"
                elif l:
                    why = f"page literal {sorted(l)}"
                if why and (m, name) not in page:
                    page[(m, name)] = f"{why} (line {node.lineno})"
                    changed = True

print("page-dependent module globals:")
for (m, name), why in sorted(page.items()):
    # readers: functions whose body loads the name
    readers = []
    for fn in ast.walk(trees[m]):
        if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            loads = [n.lineno for n in ast.walk(fn) if isinstance(n, ast.Name) and n.id == name and isinstance(n.ctx, ast.Load)]
            # default values count too
            if loads:
                readers.append(f"{fn.name}:{','.join(map(str, sorted(set(loads))))}")
    # module-level readers (derivations)
    mod_loads = []
    for node in trees[m].body:
        if isinstance(node, (ast.Assign, ast.AnnAssign)) and node.value is not None:
            if name in names_in(node.value):
                mod_loads.append(node.lineno)
    state = "LIVE" if readers else "dead in functions"
    print(f"  {m}.{name:14s} {state:18s} {why}; functions: {readers or '-'}; module-level uses at {mod_loads or '-'}")
```
