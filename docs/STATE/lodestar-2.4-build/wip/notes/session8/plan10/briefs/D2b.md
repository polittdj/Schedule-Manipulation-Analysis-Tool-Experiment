# Brief D2b' — plan9's ORACLE rules on the paged population, `progress_x` judged from `done_part` (PLAN 10; plan9's D2b CHANGED)

Your id: `D2b'` (worktree `$B/wt/D2b2`, notes `$B/notes/D2b2.md`). Group G6 with D2c and P6a (no shared file); after G5 (P5, D2a2) and G4 (P3, P4o,
D2a1) are carried in (REVISED by P10-revise: new groups). Read `$B/plan10/briefs/_COMMON-10.txt` WHOLE first, then `$B/plan9/briefs/_COMMON-D2.txt`, then plan9's brief BELOW —
where THIS HEADER and plan9 disagree, THIS HEADER WINS. Never end your turn on a run.

## You OWN (PLAN 10)
`tests/reports/page_space_oracle.py`, `tests/reports/page_space_painters.py`, `tests/reports/page_space_population.py`,
`tests/reports/test_onepager_page_space.py`, NEW `tests/reports/test_onepager_progress_oracle.py`.

## WHAT CHANGED FROM PLAN9
- THE `progress_x` RULE — NUMBERS — the lead's model checks this: the oracle recomputes it from the item's `done_part` (Compare:
  `current_done_part`) and the slide's own `t0`, `t1`, `x0`, `x1` by PLAN-10 b.2's words (REVISED [P10T-01]: `a + done_part × (b − a)`
  on the uncut bar, clamped to what is drawn), typed here — never from percent × length (ruling 24), never from a date. REVISED
  [P10T-02]: a done part that runs PAST the today line is NOT a fault (3 tasks of `Large Test File` have their Stop after the file's
  status date: UIDs 5505, 4616, 1489 — MS Project's own bar runs to Stop too). Its mutant: a layout that draws percent × length on a task whose Stop differs → named `progress_x`.
- THE POPULATION: plan9's `schedule_cases()` are judged through P4o's `build_slides(case)` and `slides_faults` (every slide on its own,
  then the union), and gain: a task with `Stop` 9 hours after its Start on a 5-month bar (a sliver,
  as UID 4593: `done_part` 0.0026), Stop = Start (no span), a 90 % task with Stop at 13:00 on its last day (NOT the whole bar), no Stop (nothing drawn + the document's
  sentence), extras long enough to need a second slide (every label whole on both).
- P4o's `slides_faults` and its eleven kinds are not yours to loosen; add your kinds beside them.

────────────────────────── plan9's brief D2b, as attacked and revised (TESTIMONY under the header above) ──────────────────────────
# Brief D2b — THE ORACLE: rules for the completed span and the slack run, schedule-shaped cases, no new role (group G2; tests only)

Your id: `D2b`. Group G2 with D2t and D2c (no shared file); after D2a is carried in. Read `$B/plan9/briefs/_COMMON-D2.txt` (part of
this brief). CONTRACT parts: D6, G8, G34, G38, G39, G40, G49. Plan sections (b.2), (b.5), (b.6), (d). You write TESTS ONLY: no file
under `src/`. Your rules are typed FROM THE PLAN'S WORDS — never import `progress_x`, `slack_run` or `format_value_days` from the code
they judge (an oracle is independent of what it judges).

## You OWN
`tests/reports/page_space_oracle.py`, `tests/reports/page_space_painters.py`, `tests/reports/page_space_population.py`,
`tests/reports/test_onepager_page_space.py`, NEW `tests/reports/test_onepager_progress_oracle.py`.

## IN (anchors by name: `scene`, `_Builder.text`, `_Builder.glyph`, `judge`, `faults`, `FAULT_KINDS`, `ITEM_KINDS`, `_string_faults`,
## `LODESTAR_ROLES`, `POLARIS_ROLES`, `dom_scene`, `unplaced`, `timeline_cases`, `compare_cases`, `build`)
1. `scene()`: (a) a placed item's run after its label is `" ".join(x for x in (run, slack) if x)` where `run` is today's
   (`(impact or delta) if risk else delta`) and `slack = item.get("slack", "")` — the slack run is IN the label's box, measured in
   `om.MONO` as the delta is; (b) an item with `progress_x` emits a glyph `done-span` (`x0 .. progress_x`, the bar's own y-extent),
   owner the item; it is NOT a new obstacle (it lies inside its own bar) — exclude `done-span` from every overlap rule exactly as the bar
   excludes its own inside texts; (c) REVISED [D2T-02]: an item with `x0 < progress_x < x1` also emits a glyph `done-mark`
   (`max(x0, progress_x − 1) .. progress_x`, the bar's y-extent), owned by the item, treated as part of its own bar by every overlap
   rule exactly as (b).
2. Fault kinds (each into `FAULT_KINDS`, each with a rule function and a `test_mutation_*` twin in `test_onepager_progress_oracle.py`):
   `progress_field`, `progress_x`, `slack_text`, `slack_legend`, `progress_legend` — exactly as plan (d). `progress_x` RECOMPUTES the
   x from the layout's own `t0`, `t1`, `x0`, `x1` (the chart's), the item's `start`/`finish` (Compare: `current_start`/`current_finish`;
   a milestone's x is its finish — `when_drawn` semantics typed here), and `progress`: `a = x0 + days(t0, s)/days(t0, t1)*(x1 − x0)`,
   `b = max(x(f), a + 3)`, `px = a + min(100, p)/100*(b − a)`, `None` when `px <= item.x0`, else `min(px, item.x1)`; tolerance 0.01 pt
   — NUMBERS — the lead's model checks this. `slack_text`: the regex of plan (d), `Decimal(was) + Decimal(change) == Decimal(now)`
   (U+2212 read as minus), at most one `(target)`, none on a REMOVED row or a risk. `progress_legend`: an entry of kind `progress`
   ⇔ some item has a `progress_x` (REVISED [D2T-01]: the layout now decides it from the same values, so this rule and a D2a built to
   the plan agree); `progress_field` faults a `progress` outside `(0, 100]` (the layout clamps [D2T-03]).
3. REVISED [D2B-03] — NO NEW ROLE. `SVG_TEXTS` reads `<text>` elements and their own class only (a `<tspan class="lss-slack">` never
   becomes a role: `$B/scratch/D2-revise/probes/unplaced.py` on 254ea1f9 → `unplaced on a painter that drew nothing: []`, `dom_scene
   problems: 24 ["in the model, never painted: …`), and `dom_scene` has no glyph reader. So: leave `LODESTAR_ROLES` / `POLARIS_ROLES`
   as they are; the slack run is judged as part of its label's text (item 1a), and a painter that drops or alters it is caught by
   `dom_scene`'s `problems` (`painted …, the model has …`). ADD a test that proves it: a hand-made texts list (the shape `SVG_TEXTS`
   returns) for a clean schedule case whose label text LACKS its run → `painted.problems` names that label; with the run → `[]`.
   Write in the module docstring that every DOM judge asserts `painted.problems == []` (NOT `unplaced`, which skips a text it never
   found). Glyph counts in the DOM are D2p's (by class and clip attributes).
4. `page_space_population.schedule_cases()` — the cases of plan (d) (≥ 24; REVISED, these included: a 30 % bar under a window whose
   left edge lies past its done part, Timeline AND Compare [D2T-01]; a target named with 255 and with 1000 characters [D2T-04]; a bar
   at 100 % and one cut on the right by a window — no mark [D2T-02]), built straight with `op.build_layout(…, extra_fields=…)`
   / `oc.build_compare_layout(compare_onepager_docs(prior, current), …)` from the builders of `test_onepager_schedule_tables.py`
   (`_task`, `_mspdi`, `_doc`, `_pair`, `_chain`, `APART`, `STAGE`, `PHASE`), each with its `Expect`. `test_onepager_page_space.py`
   judges them: `faults(layout, expect=…) == []` and `faults(json) == faults(object)`, in a NEW parametrised test — the 648 cases'
   existing tests unchanged.
5. The schedule cases include LAW-1 sentinels: an UNSELECTED field's value and an unflagged task's name `SENTINEL-UNFLAGGED` — a test
   asserts neither string is in any case's `layout_json` (LAW 1 — the lead's model checks this).

## OUT
Every `src/` file; the painters' own tests (D2c, D2p); the five-painter render judge (D2e).

## Red first (`test_onepager_progress_oracle.py` unless named)
- `test_mutation_a_span_over_the_whole_bar_is_named` (40 % drawn as 100 %: `progress_x`), `test_mutation_a_span_on_a_milestone_is_named`,
  `test_mutation_a_span_on_a_removed_row_is_named`, `test_mutation_progress_without_its_x_is_named` (`progress_field`),
  `test_mutation_an_ascii_minus_in_a_slack_run_is_named`, `test_mutation_was_plus_change_not_now_is_named`,
  `test_mutation_two_targets_are_named`, `test_mutation_a_slack_run_on_a_removed_row_is_named`,
  `test_mutation_a_run_with_no_legend_entry_is_named` (`slack_legend`), `test_mutation_a_shaded_bar_with_no_legend_entry_is_named`,
  `test_mutation_a_legend_entry_with_nothing_shaded_is_named` (`progress_legend`, the D2T-01 case),
  `test_mutation_a_progress_above_100_is_named` (`progress_field`, [D2T-03]),
  `test_a_painter_that_drops_the_slack_run_is_named_by_dom_scene` (item 3, [D2B-03]),
  `test_mutation_a_slack_run_that_crosses_the_next_item_is_named` (the box: plant a 60-character run on an item whose neighbour starts
  just after its label — RED on the unchanged oracle, which does not read `slack`).
- `test_onepager_page_space.py::test_every_schedule_case_is_clean[<case>]` and `::test_no_schedule_case_carries_an_unselected_value_
  or_an_unflagged_name` — RED before item 4 by POPULATION (the cases do not exist: the collection is empty → assert `len(cases) >= 24`).
- Each twin: the planted layout is a `dataclasses.replace` of a clean case's item — never built by the code under judgement.
MUST HOLD: `tests/reports/test_onepager_page_space.py` (its 648 cases: one run), `tests/reports/test_onepager_date_run_rules.py`,
`tests/reports/test_onepager_painters.py`, `tests/reports/test_onepager_legend_caption.py`; every file `grep -rln "page_space_oracle\|
page_space_painters\|page_space_population" tests` names that runs without a browser.

## Mutants (at most 3, of the ORACLE, in a scratch copy)
`progress_x` rule off by the 3-pt floor (the 3-pt case must be named); `slack_text` accepting ASCII `-`; the box ignoring `slack`.

## Gate
Common gate; your file; `test_onepager_page_space.py` once (time it). No `src/` change: no rebuild.
Return as the common block says, plus: the count of schedule cases, the count judged clean, and the wall time of the page-space file.
