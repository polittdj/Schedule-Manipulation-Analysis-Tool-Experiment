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
