# Brief P1a — the readable size, the `paged` switch, the slides' words, the `done_part` field (PLAN 10; P1 SPLIT by [P10B-09])

Your id: `P1a`. Group G1 with W and D2t (no shared file). Read `$B/plan10/briefs/_COMMON-10.txt` (part of this brief) WHOLE first.
Design: `$B/plan10/PLAN-10.md` b.1, b.2 (only the field), b.6, b.10. Never end your turn on a run.

## You OWN
`src/schedule_forensics/reports/onepager.py`; NEW `tests/reports/test_onepager_paged.py`.

## IN (anchors by name: `FLOORS`, `EMERGENCY`, `fit_rows`, `emergency_gutter`, `capacity_prefix`, `frame_lanes`, `settle_capacity`,
## `LEGEND_CHIPS_YIELD`, `size_notes`, `left_off_note`, `left_off_subtitle`, `legend_chips_note`, `build_layout` (`scene`, `pack`,
## `draw`), `OnePagerItem`, `_repr_since_2_4`, `LEFT_OFF_REASON`, `Words` / `words`)
1. `READABLE = FLOORS[0]` beside `EMERGENCY`. NUMBERS — the lead's model checks this. `build_layout(..., paged: bool = False)` (keyword,
   LAST; never a module global the tests patch): with `paged=True` `fit_rows`' ladder is `(READABLE,)` alone, its last check and the
   capacity trial (`emergency_gutter`) pack at `READABLE`, and the result is ONE slide's trial: rows that do not fit are still listed
   in `left_off` (P1b's splitter reads it as "does not fit"; nothing user-facing reads it on the paged path). With `paged=False` (the
   default) every line of today's code path runs unchanged. The planner's 4-hunk prototype is `$B/scratch/D3-plan/r28` (`diff -r` it
   against `$B/scratch/D3-plan/tree`).
2. With `paged=True`: no `size_notes` density sentence, no left-off sentence, no left-off subtitle; `legend_chips_note` says "… N more
   rows would go to the next slide". New words, each a function or constant, unit-tested, NOT yet called by anything user-facing:
   `CONTINUED`, `slide_subtitle(subtitle, k, n)`, `slides_note(n, said)` (schedule: "This schedule needs N slides at a readable size
   (labels 5.0 pt): every flagged task is drawn once."; Excel list: "This list needs N slides …: every row is drawn once."; Compare:
   "This comparison needs N slides …"), `OTHER_SLIDE_REASON` and the link-note words `<succ> is on slide k` (PLAN-10 b.5). LAW 1 — the
   lead's model checks this (no name of an undrawn task in any of them; there are none on the paged path).
3. `OnePagerItem.done_part: float | None = None` — the LAST field (REVISED [P10T-01]; S fills it in G2; an Excel list never sets it).
   Check what `_repr_since_2_4` keeps: an Excel list's item repr / equality / record must not move (the tripwire).

## OUT
The splitter and `build_slides` (P1b); the web seam (P1c); Compare (P2); everything else.

## Red first (`test_onepager_paged.py`)
- `READABLE == (7.0, 5.0)`; with `paged=True`: 59 overlapping rows in 1 lane → `left_off == ()`, `label_pt >= 5.0`, `row_h >= 7.0`;
  60 → `left_off` non-empty; 6 lanes: 54 / 55 (the planner's `p_cap.py` measured 59 / 54 — RE-RUN it first and pin what it prints).
  A list whose labels today shrink to 4.6 pt at a pitch ≥ 7.0 (`$B/scratch/D3-plan/probes/odd28.py` names 8 such cases) does NOT fit
  paged (the rule is the LABEL, PLAN-10 b.1). RED on the unchanged tree (missing names).
- The words: each function's exact text for n = 2 and 3, schedule / Excel / Compare.
- THE SWITCH: every one of PLAN-10 (f)'s 41 tests stays GREEN UNCHANGED — run `tests/reports/test_onepager_layout_rules.py`,
  `test_onepager_legend_caption.py`, `test_onepager_links.py`, `test_onepager_summary_fit.py`, `test_onepager_label_drop.py`,
  `test_onepager.py`, `test_onepager_painters.py`, `test_onepager_date_runs.py` (one at a time; date_runs ≈ 3 min). MUTANT (scratch copy):
  `paged` defaulting to True → the planner saw `23 failed` across the first five (`$B/scratch/D3-plan/r28_batchA.txt`) — reproduce the
  count by name.
- `OnePagerItem("L","N",d,d).done_part is None`; the field is last (`dataclasses.fields`).
- Tripwire: `tests/reports/test_record_2_2.py` green.

## Gate
Your file; `test_record_2_2.py`; the eight files above; ruff, format, mypy, bandit; the 3.10 probe of `onepager.py`
(`build_layout(..., paged=True)` on 60 rows). REBUILD NEEDED (archive member).
