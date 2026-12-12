# Brief P4o — the page-space oracle for several slides (PLAN 10; tests only)

Your id: `P4o`. Group G4 with P3 and D2a1 (no shared file); after G3 (P1c, P2) is carried in (REVISED by P10-revise: new groups). Read `$B/plan10/briefs/_COMMON-10.txt`
(part of this brief) WHOLE first. Design: `$B/plan10/PLAN-10.md` (d) — every rule is yours. The oracle is TYPED FROM THE PLAN, never
imported from the layout (except `slide_minimal`, which says so). Never end your turn on a run.

## You OWN
`tests/reports/page_space_oracle.py`, `tests/reports/page_space_population.py`, `tests/reports/test_onepager_page_space.py`; NEW
`tests/reports/test_onepager_slides_oracle.py`.

## IN (anchors by name: `faults`, `FAULT_KINDS`, `Fault`, `judge`, `scene`, `_Builder`, `item_missing`, `timeline_cases`,
## `compare_cases`, `build`, `session`, `N_TIMELINE`, `N_COMPARE`, the trait `capacity`)
1. `slides_faults(slides, expect) -> list[Fault]` with the kinds `slide_fault`, `slide_missing`, `slide_twice`, `slide_left_off`,
   `slide_small`, `slide_order`, `slide_scale`, `slide_colour`, `slide_words`, `slide_link`, `slide_pair`, `slide_minimal` — PLAN-10
   (d), each in `FAULT_KINDS`. REVISED: `slide_missing` / `slide_twice` count item keys AND risk keys [P10T-03]; `slide_order` reads a
   risk as a row of its lane, on the slide of its lane's LAST row [P10T-03], and a continuation as `lines` ending `CONTINUED` with
   `name` plain [P10T-06]; `slide_colour`: a swimlane's `color` and `index` are the same on every slide as its first-seen index in the
   whole list [P10B-05]; `slide_minimal`'s INDEPENDENT bound holds only for the shape measured — lane names `Swimlane k`, task names
   `Task nnn`, ≤ 54 rows in ≤ 6 lanes → ONE slide — never for long lane names (`$B/scratch/P10-build/probes/bound54.py` → `long lane
   names: n=54 lanes=6 row_h 6.93 label 4.60 … False`) [P10B-06]; beside it, the count judged with the layout's own trial: the FEWEST
   slides (the fill count), and whole-lane cuts when they give the same count (NOT independent: say so). `slide_small`'s numbers (5.0 pt, 7.0 pt): NUMBERS — the lead's model checks this. `slide_link`: LAW 1 — the lead's
   model checks this (a note names two DRAWN rows only).
2. `page_space_population.build_slides(case)` → `(slides, expect)` through the WEB seams `web.onepager.onepager_slides` /
   `web.onepager_compare.onepager_compare_slides` on the case's own `SessionState` with `onepager_paged = True` set on the instance
   (REVISED [P10B-07]: so the seam LODESTAR uses is the one judged; `setattr` works — `SessionState` has no `__slots__`); `build(case)` stays as it is (it is the unpaged path POLARIS² keeps, and `test_onepager_date_runs.py`'s population
   digests read it).
3. THE POPULATION gains paged cases that NEED pages: lanes taller than a slide (the `capacity` trait today stops at "no lane > one
   page" — READ — add a trait past it), ≥ 3 slides, a link across slides, Compare pairs across a slide break, and 2-row lists (one slide).
   Keep `N_TIMELINE` / `N_COMPARE` and every existing case's bytes (the date-runs population digests read them) — add, do not change.

## OUT
Progress, extras, slack rules (D2b', G4); painters; the layout.

## Red first (`test_onepager_slides_oracle.py`)
- Every paged case of the population: `slides_faults(...) == []` (the lead's whole run decides time: measure it; if > 10 minutes,
  split the cases across two test functions and say so).
- ONE MUTANT PER KIND, each planted in a slide tuple built in memory (never in `src`), each named by its kind: THE BRIEF'S MUTANT —
  slide 1 built from its rows minus the last → `slide_missing` naming that key; a risk dropped → `slide_missing` naming the risk key;
  slide 2 laid out with its own lane colours → `slide_colour`; a row on two slides → `slide_twice`; a `left_off`
  entry → `slide_left_off`; `READABLE` patched to `FLOORS[-1]` → `slide_small`; lanes sorted by name → `slide_order`; a per-slide
  `lo/hi` → `slide_scale`; a missing "Slide k of n" → `slide_words`; a cross-slide note dropped → `slide_link`; a pair's ghost moved
  to the next slide → `slide_pair`; a split at half capacity → `slide_minimal`.
- `test_onepager_page_space.py` unchanged in what it asserts of the UNPAGED population (it must stay green); its new paged test calls
  `slides_faults`.
- Tripwire: `tests/reports/test_record_2_2.py`; and `tests/reports/test_onepager_date_runs.py::test_switch_off_is_the_pinned_2_2_population`
  green (you did not move a case).

## Gate
Your files; `test_record_2_2.py`; `test_onepager_date_runs.py` (long: ~3 minutes); `test_onepager_label_drop.py` (it reads the
population by index); ruff, format, mypy (tests are not in `src/`: ruff and format only). No archive member.
