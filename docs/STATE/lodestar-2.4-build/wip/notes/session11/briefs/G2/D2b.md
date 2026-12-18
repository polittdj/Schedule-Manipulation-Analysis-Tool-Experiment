# Brief D2b (PLAN-R, G2) — THE PAGE ORACLE JUDGES THE FINISHED PART, THE SLACK RUN AND THEIR LEGEND (tests only)

id `D2b` · group G2 (beside Pa, D2c: no shared file) · HEAD `e3c2e81` · worktree `$B/wt/D2b` (lead-made; `rev-parse HEAD` must print
`e3c2e81…`, else STOP) · notes `$B/notes/D2b.md` · scratch `$B/scratch/D2b/`. **Read `$B/planR/briefs/_COMMON-R2.txt` WHOLE — part
of this brief; its "THE A177 BLOCK" wins.** Then `$B/planR/LEAD-RULINGS-A176.md` WHOLE (L-1, L-15, L-15a, L-16 bind this oracle).
Base: plan10 `D2b'` (`progress_x` from `done_part`) over plan9 `D2b` (slack rules, glyphs, twins — KEPT as amended here). Planner's
probes `$B/scratch/D2b-brief/probes/` (`proto.py`, `mut.py`, `floor.py`, `slack.py`, `slackssi.py`, `past.py`, `cand.py`, `s1.py`;
`cd <tree> && PYTHONPATH=$PWD/src:$PWD/tests python -u <probe> [mutant]`). TESTS ONLY: no `src/` file, no rebuild.

## You OWN (exactly)
`tests/reports/page_space_oracle.py`, `tests/reports/page_space_painters.py` (docstring only, item 7),
`tests/reports/page_space_population.py` (NEW `ScheduleCase`, `schedule_cases()`, `build_schedule()`; the 648 Excel cases
untouched), `tests/reports/test_onepager_page_space.py` (NEW tests only), NEW `tests/reports/test_onepager_progress_oracle.py`.
Another file needed: write `OWNS-CHANGE REQUESTED: <file> because <printed line>`; do not add it.

## IN — anchors BY NAME (each `grep -c` = 1 on HEAD; re-grep in your worktree)
oracle: `scene` (item loop: `extra = … _get(p, "delta")`, the bar glyph), `_Builder.text` (`extra` = the mono run in the box),
`_Builder.glyph`, `_sweep`, `judge`, `faults`, `FAULT_KINDS` (38), `ITEM_KINDS`, `Expect` (`lanes`, `items`, `title`), `_get`.
painters: `dom_scene`, `unplaced`, `LODESTAR_ROLES`, `POLARIS_ROLES`, `SYMBOL_CLASSES`. population: `Case`, `timeline_cases`,
`compare_cases`, `build`, `expect` (`schedule_cases`: 0). Product (READ; the oracle never imports it): `Layout.t0/t1` (ISO),
`Placed.start/finish/milestone/kind/x0/x1/progress/progress_x/slack/done_part`, `PlacedCompare.current_start/current_finish/status`,
`plot_window` (with a window `t0 = window[0]`), `build_layout(…, window=, extra_fields=)`, `build_compare_layout`, `window_compare`,
`REMOVED = "removed"`, `RISK = "risk"`. Fixtures (read-only, bare names, `test_onepager_schedule_tables`): `_task`, `_mspdi`, `_doc`,
`_pair`, `_chain`, `_chain_tasks`, `_at`, `_ssi`, `APART`, `PHASE`, `STAGE`, `TEXT3`, `UNSELECTED`, `LEFT_OUT`; Stop / Summary /
Milestone inserted after `</Finish>` (copy D2a's 8-line `_with`; do not import D2a's test module).

## QC-3 — premises EXECUTED on `git archive e3c2e81` (`$B/scratch/D2b-brief/t`), printed lines
- P1 independence: `test_the_oracle_shares_no_code_with_the_layout_it_judges` green (file: `111 passed in 61.07s`) — the rule stays
  std-lib (`decimal`, `fractions`, `re`) + `onepager_metrics`.
- P2 an independent rule (`proto.py`: Fraction x, `Decimal(repr(part))` half-up days, cut edge = `t0`) agrees with HEAD at 1e-6 pt:
  20 D2a Timeline slides `rule-bad []`, `compare items 7 shaded 4 rule-bad []`, `SSI windowed alone: layouts 3600 shown 3353 rule-bad 0`.
- P3 teeth (`mut.py`, 26 slides): `MUT ge … red ['corner', 'wd-k-2-of-3-on-the-first-day', 'wd-k-1-of-3-on-the-first-day',
  'wd-k-2-of-4-on-the-first-day']`; `MUT points … red ['corner', 'wd-k-2-of-3-on-the-first-day']`; `MUT nofloor … red []`.
- P4 the floor needs its own case (`floor.py`): 2-day bar 3/2–3/4, 50 %, Stop 3/3 08:00, beside a bar to 2028-03-31 → `day_pt 1.0919
  … width 3.0000 done_part 0.5 progress_x 114.5919 a+0.5*3 114.5919 a+0.5*2days 114.1837`; `MUT nofloor` → `rule-bad [(0, …,
  114.18…, 114.59…)]`.
- P5 HEAD's slack runs fit plan9's regex and box: 12 D2a cases `regex-bad []`, `faults-with-slack-in-box {}`; SSI pair, target 152:
  `runs 783 regex-miss 0 with was 782 was+change!=now 0`, `targets 1`.
- P6 `was + change == now` is NOT an invariant (each figure rounded alone): `now 0.01 d was 0.00 d change +0.00 d` (3 vs 1 minute);
  `worst |was+change-now| over minute grid 0.01`.
- P7 shading past the data date at HEAD (`past.py`, items alone, data date 2025-02-07, > 1 pt past `today_x`): UIDs 5505, 4616,
  1489 on BOTH SSI sides, `faults {}`.
- P8 clean on all 38 kinds at HEAD (`cand.py`, `s1.py`): `extras … faults {}`, `target-255`/`target-1000 … faults {}`,
  `ssi-compare-window items 40 shaded 5 … left_off 837 … faults {}`, `ssi-timeline-window … shaded 5 … faults {}`, S1 at 3/1, 3/10.
- P9 `Placed.done_part` is the SHADE part (`done_part=part`): a summary's is `None` at every percent — the layout cannot show a summary,
  so `Expect` must carry it. P10 Compare sets `done_part` when a window hides the current bar (`pk.cur None`): not a fault alone.

## BUILD
1. `scene()`: a non-risk item's run `extra = " ".join(x for x in (delta, slack) if x)` (`slack = _get(p, "slack", "")`); a risk keeps
   `impact or delta`. In the label's box (mono), after the last line of a wrapped label.
2. `scene()` glyphs (PLAN-R's names): per item with `progress_x`, `done-span` `x0 .. progress_x` and, iff `progress_x < x1`,
   `done-mark` `max(x0, progress_x − 1) .. progress_x`, the bar's y-extent, owner the item. `DONE_KINDS = ("done-span",
   "done-mark")`; `_sweep` SKIPS them (inside their own bar, which is judged); every other rule already filters by kind.
3. `Expect` gains LAST `summaries: tuple[str, ...] = ()` — the UNIQUE IDs (`Placed.uid` / `PlacedCompare.uid`) of the items the FILE
   marks Summary [GA-D2b-04: by UID, never by name — `Task.unique_id` is the sole identity (CLAUDE.md); a name can repeat]. Positional
   callers unchanged.
4. SIX kinds into `FAULT_KINDS` as `PROGRESS_FAULT_KINDS`, each a rule function and a twin:
   - `progress_field`: `(progress is None) != (progress_x is None)`; `progress` outside `(0, 100]`; `done_part` set and not
     `0 < v <= 1`; `progress_x`/`done_part` on a milestone or a risk; `progress_x` with no current bar (`x0 is None`, Compare
     `current_finish is None`); `progress_x` outside `[x0, x1]` by > 1e-6.
   - `progress_x` — NUMBERS: the oracle's OWN arithmetic from `done_part` (never percent, never a date), the dates (Compare
     `current_*`), `t0`, `t1`, chart `X0`, `X1`. Expected `None`: no part, a milestone, a risk, no current bar. THE LEFT CUT (D-5: no
     window field; with a window `t0` IS its first day, without one `t0` is a first-of-month ≤ every start — so `start < t0` ⇔ cut):
     if `part < 1` and `start < t0`, `k = Decimal(repr(part)) × (finish − start).days` rounded `ROUND_HALF_UP` (L-16); `k <= (t0 −
     start).days` → `None` (a point ON the first day shows nothing). Else `part >= 1` → EXACTLY `x1` (`==`); else `a = X0 +
     Fraction((start − t0).days, (t1 − t0).days)·(X1 − X0)`, `b = max(<finish's>, a + 3)`, expected `min(max(a + P·(b − a), x0), x1)`,
     `P = Fraction(Decimal(repr(part)))`, within 1e-6 pt. SHADING PAST THE DATA DATE IS NO FAULT (plan10 [P10T-02]): no rule reads
     `today_x` against `progress_x` — docstring and a pin.
   - `progress_legend`: entries of kind `progress` == `1 if any progress_x else 0`. Words NOT checked (`PROGRESS_LEGEND` is the
     operator's one constant; no test repeats it).
   - `summary_shaded` (L-1, NUMBERS): an item whose `uid` is in `expect.summaries` carries `done_part`, `progress` or `progress_x`
     [GA-D2b-04].
   - `slack_text` (NUMBERS, LAW 1): `^DS (−?\d+\.\d\d) d( \(target\)| \(was (−?\d+\.\d\d) d, ([+−]\d+\.\d\d) d\))?$` (U+2212; no
     ASCII `-`); with "was", `|was + change − now| <= 0.01` in `Decimal` (P6); ≤ one `(target)` per slide; none on a `removed` row, a
     risk, a Timeline item.
   - `slack_legend` (LAW 1): a run ⇔ exactly one `slack` entry, label `^DS: driving slack to (.+) \(working days\)$`, group not blank
     (RA-04).
   [GA-D2b-13] `scene()` appends an item's `done-span` / `done-mark` RIGHT AFTER that item's bar glyph: `_whose_label_faults`'
   `label_row_shared` loops `shapes = [g for g in sc.glyphs if g.owner.startswith("item:")]` with NO kind filter and its detail names
   the FIRST glyph of an owner it meets — the bar must stay first, so no existing fault's text moves.
5. Oracle docstring: "THE FINISHED PART AND THE SLACK RUN (LODESTAR 2.5)" — the rules in words, D-5 (source: session9
   `plan9-rev/REVISION-D2a-L6.md` "D-5 [L6A-12]", NOT PLAN-10 [GA-D2b-10]), L-1, L-15/L-16, the data date, LAW 2.
6. Population — DATA, not callables: `ScheduleCase(ident, kind, current: bytes, prior: bytes = b"", target: int | None = None, show:
   bool = False, extras: tuple[str, ...] = (), window = None, today = date(2026, 3, 1), summaries = (), parts: tuple[tuple[str, float |
   None], ...] = ())`; `schedule_cases()` (`@cache`); `build_schedule(case) -> (layout, Expect)` through the OLD seam (`_doc` / `_pair`,
   `op.build_layout(kept, today, ident, window=w, extra_fields=doc.extra_fields)` with `kept = op.window_items(doc.items, w)[0]` when
   `w` is set (else `doc.items`) [GA-D2b-03: `build_layout` RAISES on an item wholly outside the window — `ValueError 1256 item(s) lie
   wholly outside the window` on T3; the product's own seam filters first, as `onepager_view` does], `oc.build_compare_layout(
   oc.window_compare(oc.compare_onepager_docs(p, c), w)[0], today, ident, window=w)`); `Expect.items` = the KEPT items / rows only
   (an omitted one is named by its caller, never in `left_off`: `item_missing` would name 1256). `parts` WORKED BY HAND (L-15/L-15a:
   microseconds, `days = finish.date() − start.date()`, `k` half up, `k/days` to 6 places), arithmetic in a comment, never from
   `_done_part`. [GA-D2b-07] A case WITH `parts` lists EVERY drawn uid (its `None`s too — a complete map); `parts=()` means "not
   checked" and is allowed ONLY on C3/T3. ≥ 28 layouts (31 as listed below, S6 no longer among them):
   - S1 Timeline, data date 3/1 and a twin at 3/10: 1 `3/2–3/9 60 % Stop 3/5 17:00: 291600/637200·7 = 3.20 → k 3 → 0.428571`; 2
     `3/9–3/13 70 % Stop 3/12 12:00: 273600/378000·4 = 2.90 → 0.75`; 3 `3/16–3/20 20 % Stop 3/18 17:00: 205200/378000·4 = 2.17 → 0.5`;
     4 100 % no Stop → 1.0; 5 milestone 50 % → None; 6 complete SUMMARY → None; 7 in-progress SUMMARY with a Stop → None; 8 50 % no
     Stop → None; 9 0 % with a Stop → None; `summaries=("Activity 6", "Activity 7")`. HEAD printed `('1', 0.428571, 60.0, 219.3548),
     ('2', 0.75, 70.0, 407.2258), ('3', 0.5, 20.0, 568.2581), ('4', 1.0, 100.0, 809.8065)`, the rest None; at 3/10 UID 2's span
     (407.23) passes `today_x 353.55`: THE DATA-DATE CASE.
   - S2 the floor (P4). S3 D2a's five `WINDOW_DAY` shapes re-typed (three "on the first day" → none; "a day past", "k-2-of-6 rounds
     down" → shown), Timeline AND Compare. S4 a 30 % bar 3/2–3/27, window **3/16–3/24** (D2a's `WINDOW`) [GA-D2b-01: the brief's
     3/16–4/30 does not cut the bar's right end, so the third case never reaches `x1` — printed `progress_x 292.8696 ==x1 False`;
     with 3/16–3/24 `progress_x 944.0 ==x1 True`], Stop 3/10 / 3/20 / 3/26 17:00 (parts 0.32 / 0.72 / 0.96 — D2a's `STOP_PART`,
     re-worked by hand: 723600 / 1587600 / 2106000 of 2192400 s × 25 → k 8 / 18 / 24) → none / x / `== x1` (no mark), both slides.
     S5 a complete bar within 3 pt of a window's left edge (relocated: `== x1`).
   - [GA-D2b-02] S6 the hand corner is NOT a `ScheduleCase`: D2a's `_corner` is an `op.OnePagerItem(... done_part=0.9)` built in
     Python (1-day bar 3/1–3/2, window from 3/2, cut 1: `0.9 → day 1`, not past day 1 → none) — no MSPDI can carry it (L-15: a 1-day
     part is 0 or 1; WHAT FELL 10), and the population is bytes. It is built in `test_onepager_progress_oracle.py` (copy the item's
     eight fields; do not import D2a's module) as `test_the_hand_corner_is_judged_clean_in_whole_days` (`faults == []`, the item
     `done_part 0.9`, `progress_x None`); M2 is red BY THAT NAME.
   - S7 extras: `defs=APART`, `(STAGE, PHASE)`, a value with `&lt;b&gt;&amp;&quot;&apos;`, one of 122 characters. [GA-D2b-05] The
     LAW-1 sentinel: in S7's bytes replace `UNSELECTED` (every `_task` writes it in Owner, `TEXT4`) on ONE task with the ESCAPED
     `S1&lt;b&gt;&amp;&quot;&apos;` (`_ext` does not escape); assert the READ value is exactly `S1<b>&"'` (P0's way:
     `sr.display(...) == SENTINEL`), so the sentinel is really in the file.
   - C1 Compare, D2a's `_shaded_pair` shape re-typed: matched-moved 0.428571; matched-unchanged 0.75 (PRIOR's Stop gives 0.25); added
     0.5; removed, current milestone, complete summary None; complete 1.0; `summaries=("6",)` [GA-D2b-04].
     [GA-D2b-04] S1's `summaries=("6", "7")` (UIDs). [GA-D2b-07] S1 parts: 1 0.428571, 2 0.75, 3 0.5, 4 1.0, 5–9 None; S2: 1 0.5
     (86400/205200·2 = 0.84 → k 1 of 2), 2 None (no percent); S3: `WINDOW_DAY`'s fourth field; S5 1.0; S7 every uid None; C2 (each
     `_chain` pair): 1 1.0 (100 %, `_chain_tasks`' docstring "1 is 100 % complete, 2 half, 3 not started"), 2/3/4 None.
   - C2 slack (`_chain(3)` pairs, target 4): change on (`DS 2.00 d (was 1.00 d, +1.00 d)`), negative (`DS −2.00 d (was 0.00 d,
     −2.00 d)`), two day lengths (`DS 0.20 d`), show off, a target set but UNFLAGGED (named `LEFT_OUT`: entry `Unique ID 4`), long
     target 255 and 1000 characters.
   - C3/T3 `_ssi()`, window 2025-01-01–2025-06-30, data date 2025-02-07, Timeline (CURRENT's kept items) and Compare — real data
     (`shaded 5` each, `left_off` 829 / 837); no `parts` (D2a owns those witnesses). [GA-D2b-04] Their `summaries` = the 20 drawn
     UIDs the FILE marks Summary (17 in progress, 3 at 0 %, none complete — read from the fixture's own `<Summary>1</Summary>` with
     std-lib `xml.etree` over `gzip`, or as this literal, printed by the attack): `("147", "158", "160", "172", "179", "195", "1249",
     "3848", "3850", "3857", "3863", "4180", "6289", "6636", "7186", "7188", "7189", "7190", "7193", "7196")` — the in-suite REAL-data
     L-1 check (without it `summary_shaded` never sees a real summary). The test asserts the drawn set equals the literal (it moves only
     with the population, by name).
7. `page_space_painters.py` docstring, one sentence: every DOM judge asserts `painted.problems == []` (not `unplaced`, which skips a
   text it never found); the slack run is part of its label's `<text>`. NO new role (plan9 [D2B-03]); DOM glyph counts are D2p's.

## TESTS (each SEEN red first; command + summary line in notes)
`test_onepager_page_space.py` (NEW; the 111 unedited):
- `test_every_schedule_case_is_clean[<ident>]` — `faults(layout, expect=…) == []` and `faults(asdict(layout)) == faults(layout)`; red
  by population first (`assert len(pop.schedule_cases()) >= 28`).
- `test_every_schedule_case_carries_its_hand_worked_done_parts[<ident>]` — `done_part` by uid == `parts`; `progress == percent`
  where shaded. Teeth: one literal off by one k in scratch → red.
- `test_no_schedule_case_carries_an_unselected_value_or_a_left_out_name` — LAW 1: `UNSELECTED`, `LEFT_OUT` and `S1<b>&"'` (in one
  case's unselected Owner) absent from every `layout_json` / `compare_layout_json`. Teeth: a scratch case selecting Owner → red.
  [GA-D2b-05] "absent" = in NO string reached by a recursive walk of the dict (P0's `deck_oracle._strings` shape; copy it) — NEVER a
  substring test on `json.dumps` / `repr` text, where `"` and `'` are escaped and the sentinel can never be found (printed:
  `json-substring False json-ascii-false False repr False` for a dict that HOLDS it). Red by population first (`>= 28`). The teeth
  must be red BY THE SENTINEL ALONE: a scratch copy that selects Owner on the ONE task carrying `S1<b>&"'` and whose other tasks'
  Owner is not `UNSELECTED` — so a vacuous sentinel check cannot hide behind `UNSELECTED`'s own red.
`test_onepager_progress_oracle.py` (NEW; each twin a `dataclasses.replace` of a CLEAN case's item, red on the unchanged oracle):
- `test_the_progress_kinds_are_faults_not_advisories`.
- `progress_x` twins: `…a_span_drawn_from_the_percent_is_named` (S1 UID 1 at 60 % of `b − a`), `…a_whole_bar_short_of_its_end_is
  _named` (S5 at `a + 1.0·(b − a)`), `…a_sliver_on_the_windows_first_day_is_named` (S3, `x0 + 1.4e-5`, both slides), `…a_span
  _ignoring_the_floor_is_named` (S2 at `a + 0.5·(xf − a)`).
- `progress_field`: `…a_span_on_a_milestone_a_risk_or_a_removed_row_is_named[3]`, `…progress_without_its_x_and_above_100_are_named`.
- `summary_shaded`: `…a_shaded_summary_is_named` (C1 "Activity 6" given `done_part 1.0`, `progress_x == x1`, `progress 100.0` —
  consistent for `progress_x`, so only this kind names it).
- `progress_legend`: `…a_shaded_bar_with_no_entry_and_an_entry_with_nothing_shaded_are_named`.
- `test_shading_past_the_data_date_is_no_fault` — S1@3/10 clean; `today_x` planted left of every span: still `[]` (teeth: M6).
  [GA-D2b-08] No plant: S1@3/1 ALREADY has `today_x 112.0` (= the chart's `x0`) left of every span, printed `faults {}`, and S1@3/10
  has UID 1 before and UID 2 past `today_x 353.55`. The test first ASSERTS `any(p.progress_x > lay.today_x)` on each (non-vacuous),
  then `faults == []`. A planted `today_x` can cross a label (`today_line_on_label`) and fail for a reason that is not the claim.
- slack: `…an_ascii_minus_is_named`, `…was_plus_change_off_by_two_cents_is_named` (0.02 named; 0.01 NOT — P6), `…two_targets_are
  _named`, `…a_run_on_a_removed_row_a_risk_or_a_timeline_item_is_named`, `…a_run_with_no_legend_entry_is_named`, `…an_entry_with_no
  _name_is_named` (`DS: driving slack to  (working days)`), `…a_slack_run_that_crosses_the_next_item_is_named` (60 characters on a
  C2 item whose neighbour starts just past its label). [GA-D2b-12] The planted run is REGEX-VALID with `was + change == now`
  (e.g. `DS 100000000000000.00 d (was 100000000000000.00 d, +0.00 d)`, 59 characters) and the test asserts a BOX kind by name
  (`text_on_text` or `label_on_glyph`) — so `slack_text` cannot be what names it, and M5 turns it green.
- `test_a_painter_that_drops_the_slack_run_is_named_by_dom_scene` — a hand texts list (`SVG_TEXTS` shape, from `oracle.scene(lay)
  .texts` and the inverse of `LODESTAR_ROLES`) for C2-change: a label lacking its run → `painted.problems` names it; with it → `[]`.
  [GA-D2b-11] Boxes and classes may come from `oracle.scene`; the painted label TEXT may not: compose it from the layout's own
  fields as a painter writes them (`lines`/`label`, then `" "` + `delta`, then `" "` + `slack`) and assert it equals the model's box
  text — a list copied from the model agrees with any model, so only this composition makes M5 red in BOTH halves.
- `test_the_done_glyphs_are_inside_their_bar_and_skipped_by_the_sweep` — one `done-span` per shaded item, a `done-mark` iff
  `progress_x < x1`, both within the bar; an inside label over its span raises no `label_on_own_glyph`.

## MUTANTS (of the ORACLE, scratch copies, each red BY NAME; cap raised to 6)
M1 no 3-pt floor → S2. M2 cut `>=` → S3's three first-day cases + S6 (`test_the_hand_corner_is_judged_clean_in_whole_days`,
[GA-D2b-02]). M3 cut truncated (`int`) → `k-2-of-6-rounds-down` (both slides) — re-run by the attack on the independent rule:
`MUT trunc cases 26 red ['wd-k-2-of-6-rounds-down-a-day-past-the-first-day']`, `MUT none … red []`.
M4 `slack_text` accepts `-` → the ascii twin. M5 the box ignores `slack` → the crossing twin and the dom_scene test. M6 a rule
`progress_x > today_x` → S1@3/10 and the data-date pin.

## MUST HOLD (the planner's guess — the lead's set decides; grep `tests/` for `page_space_oracle`, `page_space_painters`,
## `page_space_population`, `Expect(`, `FAULT_KINDS`, `scene(`; run each non-browser file named, one at a time)
`test_onepager_page_space.py` (HEAD `111 passed in 61.07s`; after: + 12 new kind cases + yours; time it), `test_onepager_deck.py`
(P0; Pa deletes its six skips in G2 — compare by name), `_date_run_rules`, `_date_runs`, `_painters`, `_legend_caption`,
`_label_drop`, `_label_ghost`, `_layout_rules`, `_log_counts`, `_progress_layout` (D2a's, imports `faults`); tripwire
`test_record_2_2.py` (`22 passed`; red = STOP). Browser users (`test_lodestar_page_space_browser.py`,
`test_lodestar_glyph_table_browser.py`, `tests/web/test_onepager_page_space_browser.py`, `test_onepager_painters_render.py`): the lead's.

## NUMBERS and LAW 1 (stage E)
NUMBERS: the `progress_x` rule (Fraction x, floor, `== x1` at 1, 1e-6 pt); `start < t0` as THE cut test (D-5); L-16 half-up on
`Decimal(repr(part))`; `summary_shaded`; every `parts` literal; the 0.01 slack tolerance; "past the data date is no fault".
LAW 1: `slack_legend`'s non-blank name; no run on removed/risk/Timeline; the sentinel test (string walk, escaped in the bytes, red by
the sentinel alone [GA-D2b-05]).
LAW 2 [GA-D2b-06] — the lead's model checks this: a missing value draws NOTHING — the `progress_x` rule expects `None` wherever
`done_part` is `None` (S1 UID 8: in progress, NO Stop; UID 9: 0 % with a Stop) and NEVER derives an x from the percent or a date
(no percent × length: the `…a_span_drawn_from_the_percent_is_named` twin); `progress_field` names a `progress` with no `progress_x`.
OUT [GA-D2b-06]: the record (the 12th "Done part" cell, "1.0" on complete rows, the eleven-cell restore) is D2a's, pinned there —
D2b judges LIVE layouts of the OLD seam only, and no D2b test reads or writes a record.

## WHAT FELL
1. plan9 `px = a + min(100, p)/100·(b − a)` (percent × length) — OVERRIDDEN by `done_part` (ruling 24, PLAN-R 1.1).
2. plan9/plan10 "`None` when `px <= item.x0`" (points) — OVERRIDDEN by L-2/L-16 (whole days, edge from `t0`, D-5); P3: the points
   rule disagrees with HEAD on `corner`, `k-2-of-3-on-the-first-day`.
3. plan9 tolerance 0.01 pt — tightened to 1e-6 (P2); `part >= 1` exact.
4. plan9 `Decimal(was) + Decimal(change) == Decimal(now)` — FALSE as an invariant (P6); true on the SSI pair only (0 of 782).
5. plan10 witnesses false under L-15: "Stop 9 h after Start, a sliver, as UID 4593: 0.0026" (4593 → None, k 0); "90 % with Stop
   13:00 on its last day — NOT the whole bar" (→ 1.0). PLAN-R 1.1's witness values (0.002597, 0.737582, 0.712773, 0.275048,
   0.276462, 0.75, 0.091498) SUPERSEDED.
6. plan10 "3 tasks of Large Test File past the status date … second file 0" — SCOPED: the SSI pair's CURRENT has the same three (P7).
   [GA-D2b-09] NOT scoped — misread: plan10's "second file" is Large Test File2 (`plan10/notes/P10-revise.md`: "ltf2: 92; 70; 0 after
   status"), not the leveled twin that is the SSI pair's CURRENT. Both stand: LTF2 0 (plan10, not re-run here), and the leveled twin
   the same three UIDs as LTF (P7, re-run: `current uid 5505 … 4616 … 1489`, `shaded past the data date … 6`).
7. plan9 b.2 "a summary drawn as a bar: its own percent", PLAN-R's L-1 default — REVERSED (A176 L-1).
8. plan10 "no Stop: nothing drawn + the document's sentence" (sentence FELL, L-6); "extras needing a second slide", "judged through
   P4o's `build_slides` / `slides_faults`" — no P4o in PLAN-R; pages are Pa's (G2), the deck oracle P0's; D2b judges the OLD seam.
9. plan9 "G2 with D2t and D2c" — now with Pa and D2c.
10. RA-07's corner from a FILE (1-day bar, part 0.9) is unreachable under L-15 (a 1-day part is 0 or 1): it stays HAND-made, and the
    floor needs P4's 2-year case (P3).
11. plan9's `Expect` had no summary carrier (P9) — `Expect.summaries`.
UNVERIFIED: MS Project's drawing of a day-rounded bar (L-15); the painters' DOM glyphs (D2p).

## RETURN (≤ 300 words, `$B/notes/D2b-RETURN.md` and as your answer) — the common list, plus: schedule cases / layouts and how many
clean; each case's `parts` line as HEAD printed it; the six mutants' red names; the page-space file before/after (line, wall time);
`proto.py` re-run on YOUR worktree (`rule-bad` 0); "no src changed, no rebuild".

## G2 ATTACK
Attacker `D2b-attack` (A177's G2 workflow), 2026-12-06, on Opus. Tree: `$B/scratch/D2b-attack/t` = `git -C $M archive e3c2e81 src tests
tools pyproject.toml lodestar` (import proven: `…/scratch/D2b-attack/t/src/schedule_forensics/__init__.py`); probes
`$B/scratch/D2b-attack/probes/` (the planner's eight copied and re-run, plus `summ.py`, `s4.py`, `t3.py`, `p6.py`, `proto_m3.py` /
`mut_m3.py`). Nothing in M edited, no git write, `$B/wt/D2b` untouched (`rev-parse HEAD` = `e3c2e81…`).

RE-EXECUTED and SURVIVED (premises the brief states): P1 `test_onepager_page_space.py` `111 passed in 57.15s`; P2 `proto.py` 21 slides
`rule-bad []`, `SSI windowed alone: layouts 3600 shown 3353 rule-bad 0`; P3 `MUT ge … red ['corner', 'wd-k-2-of-3-on-the-first-day',
'wd-k-1-of-3-on-the-first-day', 'wd-k-2-of-4-on-the-first-day']`, `MUT points … red ['corner', 'wd-k-2-of-3-on-the-first-day']`,
`MUT nofloor … red []`; P4 `day_pt 1.0919 … width 3.0000 done_part 0.5 progress_x 114.5919 a+0.5*3 114.5919 a+0.5*2days 114.1837`,
nofloor `rule-bad [(0, 'Activity 1', 114.18…, 114.59…)]`; P5 SLACK_CASES `regex-bad []`, `faults-with-slack-in-box {}`, SSI `runs 783
regex-miss 0 with was 782 was+change!=now 0`, `targets 1`; P6 (product formatters) `3 vs 1 minute: ('0.01 d', '0.00 d', '+0.00 d',
Decimal('0.01'))`, worst over a minute grid `Decimal('0.01')`; P7 3 UIDs on each SSI side; P8 `extras … faults {}`, `target-255` /
`target-1000 … faults {}`, `ssi-compare-window items 40 shaded 5 … left_off 837 … faults {}`, `ssi-timeline-window … shaded 5 …
left_off 829 … faults {}`; S1 `('1', 0.428571, 60.0, 219.3548), ('2', 0.75, 70.0, 407.2258), ('3', 0.5, 20.0, 568.2581), ('4', 1.0,
100.0, 809.8065)`, rest None, `today_x 112.0` / `353.548…`, `faults {}`. Anchors: every name of IN found by grep on the archive
(`FAULT_KINDS` 38 entries, `STAGE`/`TEXT3` by tuple unpacking, `schedule_cases`/`ScheduleCase`/`build_schedule` 0). OWNS = PLAN-R
section 2's D2b row, file for file; no overlap with `G2/Pa.md`'s OWNS (D2c's brief absent; PLAN-R's D2c row shares no file). Rulings:
L-1 (S1 6/7, C1 6, `summary_shaded`), shade_part's four arguments (the oracle reads `Placed.done_part`, never calls it), L-15/L-15a
(hand parts), L-16 (half up, `k <= cut` → none), superseded witnesses (none used), the operator's words (not checked) — honoured.
Sources spot-checked: plan9 b.2 "A summary drawn as a bar: its own percent" (D2-PLAN.md:80-81) RIGHT; plan10 D2b' "Stop 9 hours after
its Start … 0.0026" / "90 % … NOT the whole bar" RIGHT as quoted; PLAN-10 "the second file 0" MISREAD (-09). The oracle stays
independent: rules in `page_space_oracle.py`, product imports there `{onepager_metrics}` only (P1's test).

| id | kind | the printed evidence line | ruling |
|---|---|---|---|
| GA-D2b-01 | premise (S4) | brief window 3/16–4/30: `past-the-window part 0.96 … progress_x 292.8696 ==x1 False`; D2a `WINDOW` 3/16–3/24: `progress_x 944.0 ==x1 True` | ACCEPTED |
| GA-D2b-02 | buildability (S6) | `_corner`: `op.OnePagerItem("Lane A", "Corner", … done_part=0.9)` — Python-built; `ScheduleCase.current: bytes`; WHAT FELL 10 "unreachable under L-15" | ACCEPTED |
| GA-D2b-03 | premise (build line) | `brief line: ValueError 1256 item(s) lie wholly outside the window`; `window_items kept 869 omitted 1256 items 40 left_off 829 shaded 5` | ACCEPTED |
| GA-D2b-04 | L-1 teeth on real data / identity | `timeline drawn 40 summary drawn 20 … with part/x/progress 0`; `in progress 17 zero 3`; `dup names []` (names do not collide today — UIDs for principle) | ACCEPTED |
| GA-D2b-05 | LAW 1 test vacuous | `json-substring False json-ascii-false False repr False` (a dict that HOLDS `S1<b>&"'`); `_task` writes `_ext(TEXT4, UNSELECTED)` on every task | ACCEPTED |
| GA-D2b-06 | LAW 2 line missing | `grep -c 'LAW 2'` on the brief before: 0 | ACCEPTED |
| GA-D2b-07 | test semantics | `_chain_tasks`: "1 is 100 % complete, 2 half, 3 not started"; cand `target-255 items 4 shaded 1` | ACCEPTED |
| GA-D2b-08 | test hygiene | s1: `today 2026-03-01 today_x 112.0 … faults {}` | ACCEPTED |
| GA-D2b-09 | source misread | `P10-revise.md:13: … ltf2: 92; 70; 0 after status.` | ACCEPTED |
| GA-D2b-10 | citation | `grep 'D-5' PLAN-10.md` → none; `REVISION-D2a-L6.md:235: - **D-5 [L6A-12]** D2b's oracle recomputes the window's left edge from the layout's t0` | ACCEPTED |
| GA-D2b-11 | twin teeth | `page_space_painters.dom_scene`: `if t["text"] != box.text: problems.append(…)` — a texts list copied from the model always agrees | ACCEPTED |
| GA-D2b-12 | twin isolation | brief's `slack_text` regex admits no 60-character run of HEAD's form; a non-matching plant is named by `slack_text` too | ACCEPTED |
| GA-D2b-13 | rule text stability | `page_space_oracle.py`: `shapes = [g for g in sc.glyphs if g.owner.startswith("item:")]` feeding `label_row_shared` with no kind filter | ACCEPTED |
| A-1 | premise: M3 teeth | `MUT trunc cases 26 red ['wd-k-2-of-6-rounds-down-a-day-past-the-first-day']` | REFUTED (the brief is right) |
| A-2 | premise: "every other rule already filters by kind" | `_whose_label_faults` / `_date_faults` / line 819 filter by kind; `shape_off_slide` takes all glyphs (a done glyph lies in its bar); `_sweep` is the one that must skip | REFUTED (right, with -13) |
| A-3 | premise: twelve new per-kind cases | `@pytest.mark.parametrize("kind", oracle.FAULT_KINDS)` × `SLIDES` (2) — 6 kinds × 2 = 12 | REFUTED (right) |

FINDINGS FOR THE LEAD (not D2b's to fix): (a) after the G2 carry-in, P0's `deck_oracle` judges every page with `page_space_oracle.faults`
(`deck_oracle.py:288`), so D2b's six kinds run on Pa's deck pages — P0's schedule deck cases carry no target and no percent today
(`session()` passes `None` as target), so they should stay clean; the lead's regression set decides. (b) D2c (G2, parallel) must not
judge a slack run's TEXT through `oracle.scene` in its worktree: the model's label box carries the run only after D2b lands.
UNVERIFIED here: the six oracle mutants as BUILT (the brief's oracle does not exist yet; M1–M3 proven on the planner's independent
rule only); GA-D2b-12's 59-character plant actually reaching the neighbour (the builder places it and prints the fault).
