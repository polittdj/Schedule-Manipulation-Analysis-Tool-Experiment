# Stage O — the oracle author (LODESTAR 2.4, D1: a bar's two date runs)

`S` below = `/tmp/claude-0/-home-user-Schedule-Manipulation-Analysis-Tool-Experiment/1eaa49fa-a386-5323-a882-02cf8bd1bf72/scratchpad`.

Owner files (the only two I edited, both in the worktree `S/wt-dates`, left UNCOMMITTED):

| file | state | sha256 (first 16) |
|---|---|---|
| `tests/reports/page_space_oracle.py` | edited: +358 / -3 lines (1,091 -> 1,446) | `d1c416315a89e177` |
| `tests/reports/test_onepager_date_run_rules.py` | NEW, 1,430 lines, 28 test functions, 52 collected | `fbe760ac1e5f12b3` |

Scratch (nothing of it is for the repository): `S/build/D1-O/` — `p0_build.py` … `p5_other_python.py`,
`sandbox.sh`, the stored pristine layouts, the run logs quoted below.
I did NOT read the layout stage's new code (`wt-dates/src/.../onepager.py`, `onepager_compare.py`), its test
file `tests/reports/test_onepager_date_runs.py`, or its notes (`S/build/D1*`): everything here is from the
contract's D1, the operator's ruling, the 2.2.1 code in `S/wt-pristine`, and the four maps. I did NOT run the
oracle on any layout the worktree's `src` produces (it was under edit from my first `git status` there:
`M src/.../onepager.py`, later also `onepager_compare.py`). Neither checkout other than my two files was
written: `git -C wt-pristine status --short` is empty; the main checkout was never touched.

Legend: **[E]** executed here, command given · **[R]** read at the cited lines · **UNVERIFIED**.

## 0. Read first (QC-2)

In full: the contract (`docs/STATE/lodestar-2.4-build/CONTRACT.md`, 199 lines); `tests/reports/page_space_oracle.py`
(1,091 lines); `tests/reports/test_onepager_page_space.py` (923); `tests/reports/page_space_painters.py` (619 —
how a painter's class becomes a role and is matched by `(role, n)`); maps `layout-core.md` (all 682 lines),
`compare-links-risks.md` (all 715), `tests-guards.md` §(e)-(f), `adrs-rules.md` §1.
In part, PRISTINE only: `reports/onepager.py` 1300-1499 and 1950-2209 (`place_label`, `take_row`, constants),
`reports/onepager_compare.py` 1047-1079, 1250-1319, 1400-1440, 1528-1817 (the pack, `arrow_fit`, the draw),
`web/static/lodestar_slide.js` 228-300 and `lodestar_studio.css` 350-363 (the item loop; the face of an inside
label), `page_space_population.py` 400-508, `tests/conftest.py` 1-80, `onepager_metrics.py` 60-100.

## 1. The plan's premises, attacked BEFORE the first edit (QC-3)

| # | premise | attack | verdict |
|---|---|---|---|
| P1 | the existing oracle tests pass on pristine in this container | `cd S/wt-pristine && PYTHONPATH=S/wt-pristine/src python -u -m pytest tests/reports/test_onepager_page_space.py -q -p no:cacheprovider` | **survived** [E]: `87 passed in 53.92s` |
| P2 | every 2.2 bar's label ends `(S – F)` with its own dates as m/d/yy — else "dates written once" is red on 2.2 itself | `p1_premises.py` over the 648 stored pristine layouts (pure JSON; no product code) | **survived** [E]: 13,179 bars (6,442 Timeline, 6,554 Compare current, 183 REMOVED ghost bars); 0 whose label does not end so; 0 bars with start == finish |
| P3 | "whose bar" can be read structurally, without the `status` string: the current bar; else a ghost bar with no connector and no current dates | same probe, cross-tab against `status` | **survived** [E]: `ghost bar only, no current dates` = 183 = exactly the `removed` bars; `ghost diamond only` = 211 = the `removed` milestones. **Not covered by the population:** a date window (none of the 648 slides has one) — the two windowed shapes are 0 of 22,962 items; their rule rests on hand-built twins only |
| P4 | a Timeline item always has `x0`, `start`, `finish`; a Compare item `current_*` / `prior_*`; both layouts `x0` / `x1` | same probe | **survived** [E]: no missing field; chart right edge 944 (324 Timeline slides) / 821 (324 Compare) |
| P5 | the brief: "inside a bar the bolder inside face applies, as for an inside label today — read how the oracle sizes an inside label" | read `scene()` and the painter's CSS | **FELL** [R]: the oracle boxes EVERY label, inside or not, in `om.SANS_400` (pristine `page_space_oracle.py:537`); its only inside rule is the ADVISORY `inside_overflow`. LODESTAR's own inside label keeps weight 400 (`lodestar_studio.css:360`: `.lss-label.is-in{fill:…;stroke:none}`); the bold face is the exporters' and Polaris²'s. Replaced by: a run's model box is `SANS_400` (LODESTAR), and containment is judged in the WIDEST of `INSIDE_FACES = (SANS_400, HELVETICA_BOLD)` — the set 2.2's `place_label` reserves an inside label in (`lw_in`, `onepager.py:2039`) |
| P6 | (implied by the brief) the bolder face is the wider one for a date | `om.text_width` on eight dates in five faces | **FELL** [E]: a digit is 0.600 em and `/` 0.383 in Plex Sans 400, 0.556 / 0.278 in both Helveticas: `6/1/27` at 10 pt is 31.66 pt in Plex 400, 27.80 in Helvetica(-Bold), 32.74 in Plex 600. For a DATE LODESTAR's regular face is the widest of the layout's three, so the widest-face rule binds only through a painter's MEASURED box (twins: a PDF-narrow box that fits where LODESTAR's does not) |
| P7 | "first-fit unchanged" (a 4-pt gap between neighbours) keeps "the nearest shape is its own" true for a date that stands 5 pt from its bar | arithmetic on the contract's numbers, then `p4_neighbour_gaps.py` on the pristine population | **FELL** — finding F1 (§5) |

## 2. What was done

### 2.1 The oracle (`tests/reports/page_space_oracle.py`)

Additions only, except three lines of 2.2's rules that now also read the runs (and are identical when an item
has none): `_today_faults`' role tuple, and the two `min(...)` of `_whose_label_faults`.

* **Model.** Per item, `scene()` reads `start_label / start_x / start_anchor / start_inside` and
  `finish_*` (attributes or keys; absent = no run). A run with a label and an x becomes a text of role
  `"start-date"` / `"finish-date"` (`START_ROLE`, `FINISH_ROLE`, `DATE_ROLES`), owner `item:i`, one line at the
  item's label size, baseline `y + 0.35 em` on the ITEM's row (never `label_y`), face `SANS_400`, set from
  the x its anchor holds. Ordinal `n` = the n-th run of that role in the items' order (what
  `page_space_painters.dom_scene` matches a painted class by).
* **Whose bar** (`Scene.dated`, one `Dated` per item, built by `_dated`): the item's CURRENT bar with its
  current dates (Timeline `start`/`finish`; Compare `current_*`); else, for a row with no current shape, no
  connector, a ghost BAR and no current dates (a REMOVED row), that ghost bar with the PRIOR dates; else none
  (`what` says why: a milestone, a risk, a row whose current side is not on the slide).
* **Constants** (each one place): `DATE_GAP = 5.0`, `DATE_INSET = 2.0`, `DATE_APART = 4.0`, `DATE_TOL = 0.1`,
  `CHART_SLACK = 1.0`, `INSIDE_FACES = (SANS_400, HELVETICA_BOLD)`, and the flag
  `DATE_NEARER_OTHER_SHAPE_IS_FAULT = True`.
* **Kinds.** `DATE_FAULT_KINDS` (12) are appended to `FAULT_KINDS` (26 -> 38); `ADVISORY_KINDS` gains
  `date_run_near_other_shape` (10 -> 11), raised only with the flag off.
* **Independence kept:** the only product import is still `schedule_forensics.reports.onepager_metrics`
  (the date format, the faces and the gaps are restated here, not imported) — the existing
  `test_the_oracle_shares_no_code_with_the_layout_it_judges` passes.

### 2.2 The rules, their classes and their twins

All twins are in `tests/reports/test_onepager_date_run_rules.py`; every slide is a dict typed by hand with
its arithmetic in a comment (`dated()`: a Compare slide, seven items on six rows; `timeline()`: the same idea
in a Timeline's keys; `plain()`: `dated()` as 2.2 drew it). `RED[kind]()` is ONE break per class on which the
oracle must raise that class and no other (`test_mutation_each_date_rule_is_named_by_its_own_class_and_no_other[kind]`).

| # | rule (the brief's wording) | class | red twin(s) | clean twin |
|---|---|---|---|---|
| 1 | a run off the slide or outside the chart area | `date_run_outside_chart` (+ the standing `off_slide`) | `_red_outside_chart` (start run from 110.84, chart from 112); `…outside_the_chart_or_off_the_slide` (right edge; off slide; the 1-pt bound; a PDF-narrow measured box) | `dated()`; a bar from 147.66 (run from 111.0) |
| 2a | a run's ink on any other TEXT | `date_run_on_text` | another item's label (`_red_on_text`), its own name, an inside name on an inside run, another item's tag, a swimlane name, another item's run, a month label, the legend | `dated()`; a label ending where the run begins |
| 2b | a run's ink on any SHAPE not its own bar | `date_run_on_glyph` | another item's diamond (`_red_on_glyph`), bar, check; its OWN check | `dated()` (item 2: runs inside their own bar) |
| 2c | link shafts under, heads and tags over: ADVISORY | `link_shaft_on_text`, `link_head_on_text`, `link_tag_on_text` (unchanged kinds) | `test_links_over_a_date_run_are_reported_never_failed` — also: at 5 pt a 4.2-pt head is 0.8 pt CLEAR of the date; at 3 pt it is 1.2 pt on it | — |
| 3 | an OUTSIDE run not beside its own shape at the stated gap | `date_run_not_beside_bar` | `_red_not_beside` (4 pt); finish 4 pt; wrong anchor (same ink); no x; a REMOVED row 10 pt from / into its ghost bar; 10 pt INTO its own bar | gaps 4.95 and 5.05 |
| 4 | an INSIDE run not within its own bar | `date_run_outside_bar` | `_red_outside_bar` (3-pt inset); finish 3 pt; wrong anchor; no x; past the bar's end (start) and past its start (finish); a PDF-narrow measured box that LODESTAR's face overflows | insets 1.95 / 2.05; a bar 0.34 pt longer than the run |
| 4b | (D1: "4 pt between two inside runs") | `date_runs_too_close` | `_red_too_close` (2.00 pt); 3.8; 0.5; overlapping | 4.0 and 3.95 pt |
| 5 | on Compare, a run beside or across the PRIOR ghost or under the move's connector | `date_run_by_ghost` | across (`_red_by_ghost`); 2.34 pt from the ghost vs 5 from its bar; a pulled-in bar's finish run; under a lowered connector (outside AND inside run) | 5 pt each side; an inside run over a ghost its own solid bar covers; a REMOVED row beside its ghost bar |
| 5b | (the contract's "beside its OWN shape") | `date_run_nearer_other_shape` · advisory `date_run_near_other_shape` with the flag off | a diamond 4 pt from a start run (`_red_nearer_other`); another item's bar 4 pt after a finish run | 5 pt each side; the same diamond on another row |
| 6 | a run's text not the item's own date in m/d/yy | `date_run_wrong_date` | `_red_wrong_date`; padded; 4-digit year; swapped; a Compare bar reading the PRIOR date; a REMOVED bar not reading it; no date to hold it to | `dated()` |
| 7 | a bar with exactly one of the two runs | `date_runs_not_both` | `_red_not_both`; start missing; a REMOVED bar | `dated()`; item 6 (neither) |
| 8 | runs AND a label that still carries the dates, or neither | `dates_not_once` | `_red_not_once`; the finish alone; a run-less bar with no / one / hyphenated date; a REMOVED bar with a wrong prior date | a date the operator typed into the NAME; a one-day bar's single date; the old label |
| 9 | a milestone carrying a run | `date_run_without_bar` | `_red_without_bar`; a risk; a REMOVED milestone; a row beyond a date window's edge (with and without date fields); a ghost-only row that still has current dates | `dated()` items 1 and 4 |
| — | "the data-date line breaks at a date run as at any label" (D1) | `today_line_on_label` (existing kind, now also for a run) | the line through two runs; half a gap; the header flag does not demote it | gaps covering both |
| — | the name "with the bar plus its outside dates as the shape" (D1) | `label_not_by_own_shape` (existing; a run now counts as the item's) | a diamond 2 pt after a name that is 3 pt from its own run; a label on its own rows under neither bar nor run | a diamond 10 pt after the name (45.66 pt from its bar); a label under its start run alone |
| — | no run -> exactly 2.2 | every existing kind | `test_a_slide_with_no_run_is_judged_as_it_was` (+ the differential, §3.3) | `plain()`; the eight fields absent; no dates at all |

Also pinned: the box of a run (`test_a_date_run_is_a_text_of_its_item_boxed_on_the_items_own_row`: advance wide,
one em tall, on the item's row even when the name is on rows of its own; the item's `label_pt`; the ordinals);
a run a painter did not draw is still judged by its fields; the verdict does not depend on the carrier
(attributes vs keys, 14 slides); a census (`test_every_date_rule_the_oracle_holds_has_a_red_twin_here`: the
oracle's `DATE_FAULT_KINDS` == the twelve typed in the test == the keys of `RED`).

## 3. Red / green pairs (QC-1) — commands as run

### 3.1 RED-0, the state where every claim is false: the twins against the 2.2.1 oracle (no date rule)

```
S/build/D1-O/sandbox.sh red0 S/wt-pristine/tests/reports/page_space_oracle.py \
    S/wt-dates/tests/reports/test_onepager_date_run_rules.py -- --tb=no -rf
-> 38 failed, 14 passed in 0.33s          (log: S/build/D1-O/red0_run.txt)
```
`sandbox.sh` copies ONE chosen oracle and the test file(s) into a scratch `tests/` tree and runs one pytest
process with the PRISTINE sources, from the pristine checkout. The 38 fail on an assertion or on a missing
name inside the test body, never at import (the twelve classes are typed in the test file for that reason).
The 14 that pass are the carrier twins, whose claim is equally true of the old oracle — their red twin is
the mutant "the eight fields read from a mapping only" (14 failed).

### 3.2 GREEN, in the worktree

```
cd S/wt-dates && PYTHONPATH=S/wt-dates/src python -u -m pytest tests/reports/test_onepager_date_run_rules.py -q -p no:cacheprovider
-> 52 passed in 0.76s
```
(First run of the first draft: 48 passed, 1 failed — MY twin was wrong, not the oracle: the data-date line at
x 760 crossed a hand-built label that reached 667.9..818, and the oracle named it. The twin moves its line.)

### 3.3 Each rule broken on its own: 48 mutants of the new oracle, in scratch copies

```
cd S/build/D1-O && python -B p3_mutants.py
-> 48 mutants: 0 survived, 0 killed but not by the named twin      (log: S/build/D1-O/mutants_run.txt)
```
Each mutant is the worktree's oracle with one textual replacement that must match exactly once, run through
`sandbox.sh`; "killed by name" = the test whose name states the rule is among the failures. One mutant
SURVIVED the first run ("a ghost with a connector is the row's bar": the connector test was redundant with the
current-dates test wherever an item carries dates) — a twin was added (a row beyond a window's edge that
carries no date fields) and it is killed. Failures per mutant (of 52):

| mutant | failed |
|---|---|
| without_bar: the fault dropped | 5 |
| whose bar: a REMOVED row's dates read from the CURRENT side | 33 |
| whose bar: a ghost is the bar of a row that still has current dates | 1 |
| whose bar: a ghost with a connector is the row's bar | 1 |
| not_both: the fault dropped | 3 |
| wrong_date: the fault dropped | 5 |
| wrong_date: the date written padded | 36 |
| once: runs AND a label that still carries the dates passes | 3 |
| once: a bar with no run and no date in its label passes | 2 |
| once: a one-day bar must write its day twice | 1 |
| once: ONE date is enough for any bar | 1 |
| once: a date in the operator's own task name counts as a second date | 1 |
| beside: the 5-pt gap not held | 7 |
| beside / inside: the anchor not held | 2 |
| beside / inside: a run with no x passes | 2 |
| inside: the 2-pt inset not held | 3 |
| inside: a run past the bar's other end passes | 2 |
| inside: judged in the box's own face, not the widest | 2 |
| too_close: the fault dropped | 3 |
| chart: the fault dropped | 5 |
| chart: judged in the box's own face, not the widest | 1 |
| a run no painter drew: its missing box is read all the same | 1 |
| chart: no overhang allowed | 1 |
| the row: a run set on its LABEL's row, not its item's | 2 |
| the numbers: an outside run 4 pt from its bar | 35 |
| the numbers: two inside runs 2 pt apart are enough | 3 |
| the numbers: an inside run 3 pt inside its bar's end | 33 |
| the numbers: half a point of tolerance | 3 |
| the faces: an inside run judged in Helvetica-Bold alone | 1 |
| on_text: a run on a text is a plain text_on_text | 6 |
| on_glyph: another item's shape under a run passes | 4 |
| on_glyph: its own check under a run passes | 1 |
| on_glyph: the bar a run is set inside is a shape under it | 33 |
| today: a run is a header's text to the data-date line | 1 |
| ghost: a run under the move's connector passes | 2 |
| ghost: a run ACROSS its ghost is only 'near' it | 1 |
| ghost: a run nearer its ghost than its bar passes | 1 |
| ghost: as near as its own bar counts as nearer | 1 |
| ghost: a run INSIDE its bar is held to the ghost under that bar | 1 |
| ghost: a REMOVED row's ghost is a PRIOR ghost to its own runs | 1 |
| nearer_other: the rule dropped | 3 |
| nearer_other: as near as its own bar counts as nearer | 1 |
| nearer_other: a shape on ANOTHER row counts | 33 |
| nearer_other: a shape UNDER the run is also 'nearer' | 3 |
| nearer_other: the flag ignored | 1 |
| the name: its own date run is not part of what it stands beside | 1 |
| the name: on rows of its own it must stand under the BAR alone | 1 |
| the carrier: the eight fields read from a mapping only | 14 |

### 3.4 "The switch-off population judges exactly as before" — the differential, and ITS red twin

```
cd S/wt-pristine && PYTHONPATH=S/wt-pristine/src python -B S/build/D1-O/p2_differential.py
-> fault kinds 26 -> 38; advisory kinds 10 -> 11
   1296 judgements (648 slides x 2 carriers) in 78.0s
   faults     old 0 {}            faults     new 0 {}
   advisories old 1416 == new 1416 (link_shaft_on_text 954, label_on_own_glyph 262, link_head_on_text 98,
                                    link_tag_on_text 60, link_tag_on_glyph 38, today_line_on_link_tag 4)
   text boxes compared (json carrier): 73895; items 22962, of them bars judged by the dates-once rule 13179
   SLIDES WHOSE VERDICT DIFFERS: 0                       (log: S/build/D1-O/differential_run.txt)
```
Old = `wt-pristine`'s oracle, new = the worktree's (sha `d1c41631…`), both on the layouts the PRISTINE
product code builds; compared per slide and per carrier (the dataclass and its `asdict` JSON): the fault list
with the expectation, the advisory list, and every text box — kind, where and detail in order, not counts.
RED twin of the differential itself (a mutant oracle whose dates-once rule wants a hyphen for the en dash):
```
… p2_differential.py S/build/D1-O/sandbox/mutants/differential-red-twin-hyphen.py
-> faults new 26358 {'dates_not_once': 26358}; SLIDES WHOSE VERDICT DIFFERS: 1232; exit 1
```
(26,358 = 13,179 bars x 2 carriers: every 2.2 bar really is held to the rule.)

### 3.5 The existing oracle tests: nothing of 2.2 moved

```
cmp wt-dates/tests/reports/test_onepager_page_space.py wt-pristine/…           -> identical (not edited)
sandbox.sh existing-old-oracle <pristine oracle> <that file>                   -> 87 passed in 54.10s
sandbox.sh existing-new-oracle <worktree oracle> <that file> <the twins>       -> 163 passed in 54.83s
```
163 = 87 + 24 (the file parametrizes its population test over `FAULT_KINDS`: 12 new classes x 2 slides, all
green on 2.2's layouts) + 52 twins. Those 24 new ids CAN fail: the same file against the hyphen mutant of
§3.4 —
```
sandbox.sh existing-mutant-oracle S/build/D1-O/sandbox/mutants/differential-red-twin-hyphen.py <that file> -- --tb=no -rf
-> 4 failed, 107 passed in 54.06s: …has_this_fault[timeline-dates_not_once], …[compare-dates_not_once],
   test_every_slide_of_the_population_keeps_the_page[timeline] and [compare]
```
In the worktree itself, WITHOUT judging any layout (`src` there is the
layout stage's work in progress — its slides are the reconcile stage's to judge):
```
cd S/wt-dates && PYTHONPATH=S/wt-dates/src python -u -m pytest tests/reports/test_onepager_page_space.py \
  tests/reports/test_onepager_date_run_rules.py -q -p no:cacheprovider \
  -k "not population_has_this_fault and not keeps_the_page and not is_a_class_this_module_asserts and not reads_a_layout_and_its_json_alike"
-> 83 passed, 80 deselected in 2.01s        (31 hand-built tests of the existing file + my 52)
```
Six OTHER test files that feed 2.2 layouts to the oracle (`test_onepager_label_ghost`, `_label_drop`,
`_legend_caption`, `_log_counts`, `_layout_rules`, `test_onepager_painters`), pristine sources, in the sandbox:
`190 passed` with the pristine oracle (73.79 s) and `190 passed` with the worktree's (76.27 s).

### 3.6 Lint; other interpreters

`cd S/wt-dates && ruff check tests/reports/page_space_oracle.py tests/reports/test_onepager_date_run_rules.py`
-> `All checks passed!`; `ruff format --check` on the two -> `2 files already formatted`.
`p5_other_python.py`: the verdicts the worktree's oracle gives 54 slides (the 14 hand-built ones — 12 faults of
12 classes — and 40 stored pristine layouts) under 3.13.18 are reproduced by the same file under 3.10.20,
3.11.18 and 3.12.3 (`differing: []` each; no pytest on those interpreters, so the test FILE ran on 3.13 only).

## 4. Pins moved

None. I edited no existing test. One NUMBER moves by construction and is worth knowing:
`tests/reports/test_onepager_page_space.py` collects 111 tests where it collected 87 (its
`test_no_slide_of_the_population_has_this_fault` is parametrized over `oracle.FAULT_KINDS`, now 38). The count
"26 fault kinds" is written in ADR-0545:153, `HANDOFF-ARCHIVE.md:135` and `SESSION-LOG.md:20456` — records of
their day, not pins.

## 5. Findings for the lead

**F1 — the contract's own numbers break "the nearest shape is its own" (P7).** The packer keeps 4 pt between
neighbours of a row (`take_row`: `row_end[r] + 4 <= ext0`; D1: "first-fit unchanged"); G3 puts a date 5.0 pt
from its bar. In 2.2 a label stood 3 pt from its shape (measured by `p1_premises.py`: all 8,514 labels that
stand beside a bar with no check between are at 3.000 pt),
so a neighbour at 4 pt was always the FARTHER shape and `label_not_by_own_shape` held by construction. A date
5 pt from its own bar and 4.x pt from the next item's diamond (or bar with an inside date, or ghost, or check)
is nearer the WRONG shape — and with dates on both ends of every bar, a date between two shapes is exactly
the one a reader cannot assign. How often does the packer leave less than 5 pt? Measured on the pristine
population (`p4_neighbour_gaps.py`): 7,204 pairs of neighbours on a shared row; **56 pairs (0.78 %) on 40 of
648 slides** stand 4.0-5.0 pt apart (smallest 4.003; none under 4). Under D1 only the pairs where a RUN faces
a SHAPE count, and the extents change, so the real number is the reconcile stage's to measure — the oracle
names each one `date_run_nearer_other_shape` (FAULT by default; `DATE_NEARER_OTHER_SHAPE_IS_FAULT = False`
makes it the advisory `date_run_near_other_shape`). This rule is NOT in the brief's list; I added it because
the contract says "beside its OWN shape" and the oracle's standing standard (review of 2026-12-01) is that
proximity decides whose a text is. The remedies are the lead's: more than 5 pt between a run and a
neighbour's shape in the packer, or the flag.

**F2 — the same arithmetic would have failed every name.** With the dates between a name and its bar, 2.2's
`label_not_by_own_shape` measures the name 45 pt from "its own shape" and any neighbour inside that distance
as nearer. I took the contract's sentence ("the bar plus its outside dates as the shape"): an item's own date
runs count as what its name stands beside (or, on rows of its own, under). Twin and mutant in §2.2 / §3.3.

**F3 — for the painter stage.** (a) The moment a layout emits runs, every painter proof that matches painted
texts to `oracle.text_boxes` reports them "in the model, never painted" until that painter draws them under a
class mapped to `start-date` / `finish-date` — by design ("role maps are extended, never bypassed").
(b) `page_space_painters._role` returns the FIRST class of its map a text carries: a run that also carries the
label's class must be listed before `lss-label` / `op-label`, or it takes a label's ordinal. (c) The model
face of a run is `SANS_400`, inside or out (as an inside label's is); if a painter sets an inside run in
another face, the model face in `scene()` and `INSIDE_FACES` are the two places. (d) `DATE_TOL = 0.1 pt` is
applied to measured boxes too.

**F4 — forward, for D6.** `dates_not_once` holds a run-less bar's label to END with its dates, and a bar with
runs to carry no date of its own beyond its name: an extra field after the name (` · BL 3/1/27`) will meet
both. That stage must extend the rule with its marks.

**F5 — the population has no date window.** Every windowed case (a row beyond the edge, a cut bar) is judged
on hand-built twins and on whatever windowed cases the six other test files hold (they pass, §3.5).

## 6. Deviations from the brief / the contract, and readings taken where they are silent

1. **Two rules beyond the brief's list:** `date_run_nearer_other_shape` (F1) and `date_runs_too_close` (D1's
   "4 pt between two inside runs" — nearer, two dates read as one string; the standing convention "abutting is
   not crossing" would otherwise pass them).
2. **Its OWN check under a run is a FAULT** (`date_run_on_glyph`), though the brief's bullet says "not its own
   item's": 2.2's last-resort place for the check is the bar's inside-left end (`onepager.py:2077-2079`) —
   exactly where an inside start date goes. Its own NAME or tag on a run is `date_run_on_text` (as "a label on
   its own tag is text on text too").
3. **New class names, not `text_on_text` / `label_on_glyph`,** for a run's overlaps (each rule then has its own
   population test id and its own count); the data-date line through a run reuses `today_line_on_label`.
4. **A REMOVED row (G1's parenthesis is ambiguous):** it MAY carry runs — beside its ghost bar, reading the
   PRIOR dates — or none (then its label is the old one, with the prior dates). Both pass. If the ruling is
   "none", drop the ghost-bar branch of `_dated` and a run there becomes `date_run_without_bar`.
5. **A row whose current side is beyond a date window** has no bar on the slide: a run on it is
   `date_run_without_bar` (it is drawn the old way). The contract does not say.
6. **"Beside the PRIOR ghost"** = the ghost nearer than the run's own bar (strictly; 5 pt each side passes, as
   an equal label does today). The layout's own clearance (`max(6, em)`) is not restated. **"Under the
   connector"** = the ink boxes intersect (a label's halo is not judged anywhere in this oracle). An INSIDE run
   over a ghost that its own solid bar covers is no fault.
7. **Inside:** the 2-pt inset at the run's own end and the 4 pt between two inside runs are held (to 0.1 pt);
   the far end is held to the BAR'S EDGE ("inside the bar extents"), not to a second 2-pt pad.
8. **The chart area** is x only: `x0 - 1 .. x1 + 1` (the contract's numbers), in the widest face.
9. **A one-day bar** drawn the old way may write its day once (`slide_label` does for equal dates).
10. **With runs the label is not held to be the name ALONE** — only to carry no date beyond the name (so a
    later stage's extras are not this rule's business).
11. **A run with a label and no x** is a fault of its placement class; a run whose item carries no (readable)
    date is `date_run_wrong_date` — it cannot be verified, and silence is not a pass.
12. **A hand-built item with no run AND no date fields** is not held to the dates-once rule (the existing test
    file's `clean()` slide has neither; real layouts always carry both).
13. **The name on rows of its own** may stand under its outside date run alone ("the bar plus its outside
    dates as the shape"); the contract's step 4 says "under the bar". One line to tighten.
14. **The "existing oracle tests" were not run over the worktree's layouts** (brief, step 4, reads both ways):
    the worktree's `src` was the layout stage's work in progress, and judging its slides is the reconcile
    stage's. They were run whole against 2.2's layouts in the sandbox, and their 31 hand-built tests in the
    worktree.

## 7. UNVERIFIED

* What the oracle says of the layout stage's slides — not run, by instruction. In particular how many
  `date_run_nearer_other_shape` (F1) there are.
* Any windowed layout carrying runs (F5); any real `CompareLayout` / `Layout` DATACLASS carrying the eight
  fields (the carrier twin uses attribute objects built from the hand-made JSON; 2.2's dataclasses, which lack
  the fields, are covered by the differential).
* The painters: nothing painted was measured in this stage (no browser, no poppler). `DATE_TOL` against a
  real renderer's rounding is an estimate (LibreOffice's 1/100 mm) — a painter proof settles it.
* The twins under Python 3.11 through pytest (only the oracle's verdicts were re-run there, §3.6); CI's 3.11
  job settles it.
* `lodestar/LODESTAR.pyz` lockstep tests (`tests/lodestar/test_lodestar_pyz.py`): not run and not mine — test
  files are not carried by the archive, so this stage does not move them.
