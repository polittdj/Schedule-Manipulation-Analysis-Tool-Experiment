# Brief P1c — the Timeline's web seam `onepager_slides` and the paged census (PLAN 10; P1 SPLIT by [P10B-09])

Your id: `P1c`. Group G3 with P2 (no shared file); after G2 (P1b, S) is carried in. Read `$B/plan10/briefs/_COMMON-10.txt` (part of this
brief) WHOLE first. Design: `$B/plan10/PLAN-10.md` b.3, b.10. Never end your turn on a run.

## You OWN
`src/schedule_forensics/web/onepager.py`; NEW `tests/reports/test_onepager_slides_census.py`.

## IN (anchors by name: `web/onepager.py::onepager_layout`, `_onepager_layout` (its TWO `build_layout` calls), `web/onepager_common.py::
## cached_layout` (READ ONLY), P1b's `build_slides`; `tests/reports/page_space_population.py` (READ ONLY: `timeline_cases`, `session`))
1. `onepager_slides(st, today, made)`: `getattr(st, "onepager_paged", False)` decides; off → `(onepager_layout(st, today, made),)`; on →
   the slides, cached through `cached_layout(st, "onepager-slides", key, …)` (its own page name: a paged and an unpaged result never share
   a slot). `_onepager_layout`'s two `build_layout` calls are mirrored by two `build_slides` calls. `onepager_layout` is UNCHANGED.
2. THE CENSUS (a pin by name): the population's 324 timeline cases through `onepager_slides` on the population's own `SessionState`
   with `onepager_paged = True` set on the instance (`setattr` works: `SessionState` has no `__slots__`): slides per case, digested and
   the distribution pinned (the planner's bound, ruling 28 alone: ≥ 2 slides for 47 cases, ≥ 3 for at least 4). NUMBERS — the lead's
   model checks this.

## OUT
Compare (P2); the oracle (P4o); actions, server, page.

## Red first (`test_onepager_slides_census.py`)
- A `SessionState` without the attribute → one slide, `onepager_slides(...)[0] == onepager_layout(...)`; with it → the slides of
  `build_slides`; the cache slots of the two never collide (lay out both, then each again: equal objects).
- The census pin. MUTANT (scratch copy): `onepager_slides` ignores the attribute → the census goes red by name.
- POLARIS²: the eleven `tests/web/test_onepager_*.py` non-browser files green UNCHANGED (one at a time). Tripwire `test_record_2_2.py`.

## Gate
Your files; `test_record_2_2.py`; the eleven POLARIS² files; `tests/reports/test_onepager_window.py`; ruff, format, mypy, bandit; the
3.10 probe. REBUILD NEEDED.
